#!/usr/bin/env python3
"""Host-side updater for the existing Terrarium Compose app. No inference calls."""
import argparse
import fcntl
import json
import os
from pathlib import Path
import re
import sqlite3
import subprocess
import tempfile
import time

REPOSITORY = 'ghcr.io/arod7533/ai-terrarium'
CHANNEL = REPOSITORY + ':stable'
DATA = Path('/DATA/AppData/terrarium')


def command(*args):
    return subprocess.check_output(args, text=True, stderr=subprocess.PIPE, timeout=180).strip()


def inspect(target):
    return json.loads(command('docker', 'inspect', target))[0]


def replace_image(text, digest):
    if not re.fullmatch(re.escape(REPOSITORY) + r'@sha256:[0-9a-f]{64}', digest):
        raise ValueError('Expected an immutable Terrarium digest')
    pattern = re.compile(r'^(\s+image:\s*)[^\n]+$', re.MULTILINE)
    if len(pattern.findall(text)) != 1:
        raise ValueError('Expected exactly one image in the installed Compose file')
    return pattern.sub(lambda m: m[1] + digest, text)


def atomic_write(path, text):
    stat = path.stat()
    fd, temporary = tempfile.mkstemp(dir=path.parent, prefix='.terrarium-update-')
    try:
        with os.fdopen(fd, 'w') as output:
            output.write(text)
            output.flush()
            os.fsync(output.fileno())
        os.chmod(temporary, stat.st_mode & 0o777)
        os.chown(temporary, stat.st_uid, stat.st_gid)
        os.replace(temporary, path)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)


def check_idle(directory):
    databases = list(directory.glob('*.sqlite'))
    if not (directory / 'terrarium.sqlite').is_file():
        raise ValueError('Existing app ledger is missing; refusing update')
    for path in databases:
        with sqlite3.connect(path.resolve().as_uri() + '?mode=ro', uri=True, timeout=5) as db:
            tables = {r[0] for r in db.execute("SELECT name FROM sqlite_master WHERE type='table'")}
            if 'app_runs' in tables and db.execute(
                    "SELECT 1 FROM app_runs WHERE status IN ('queued','running','pausing') LIMIT 1").fetchone():
                return False
            if 'inference_attempts' in tables and db.execute(
                    "SELECT 1 FROM inference_attempts WHERE status IN ('prepared','dispatched','overrun') LIMIT 1").fetchone():
                return False
    return True


def healthy(expected_image, timeout=90):
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        try:
            info = inspect('terrarium')
            if (info['Image'] == expected_image and info['State'].get('Running')
                    and info['State'].get('Health', {}).get('Status') == 'healthy'):
                return True
        except subprocess.SubprocessError:
            pass
        time.sleep(2)
    return False


def update(bootstrap=False):
    current = inspect('terrarium')
    labels = current['Config'].get('Labels') or {}
    config_value = labels.get('com.docker.compose.project.config_files', '')
    if not config_value or ',' in config_value:
        raise ValueError('Expected one existing Compose config file; inspect app labels first')
    config = Path(config_value)
    project = labels.get('com.docker.compose.project', '')
    if not config.is_absolute() or not config.is_file() or not re.fullmatch(r'[a-z0-9][a-z0-9_-]*', project):
        raise ValueError('Cannot identify the installed Compose project/config')
    if labels.get('com.docker.compose.service') != 'terrarium':
        raise ValueError('Unexpected Compose service')
    mounts = {m['Destination']: m for m in current['Mounts']}
    if (mounts.get('/data', {}).get('Source') != str(DATA)
            or mounts.get('/run/secrets/openrouter_api_key', {}).get('RW') is not False):
        raise ValueError('Existing data/secret mounts do not match the expected app')
    compose = ['docker', 'compose', '-p', project, '-f', str(config)]
    if command(*compose, 'config', '--services').splitlines() != ['terrarium']:
        raise ValueError('Refusing to change a multi-service project')
    command('docker', 'pull', CHANNEL)
    image = inspect(CHANNEL)
    digests = [d for d in image.get('RepoDigests', []) if d.startswith(REPOSITORY + '@sha256:')]
    if len(digests) != 1:
        raise ValueError('Cannot resolve the tested channel to one digest')
    revision = (image['Config'].get('Labels') or {}).get('org.opencontainers.image.revision', '')
    if not re.fullmatch(r'[0-9a-f]{40}', revision):
        raise ValueError('Published image has no source revision')
    if current['Image'] == image['Id']:
        print('Terrarium is already current: ' + digests[0])
        return
    if not bootstrap:
        supported = command('docker', 'exec', 'terrarium', 'python', '-c',
                            'import terrarium.maintenance; print("supported")')
        if supported != 'supported':
            raise ValueError('First update requires an explicit --bootstrap while app is idle')
    lock_path = DATA / 'maintenance.lock'
    created = not lock_path.exists()
    with lock_path.open('a+') as lock:
        if created:
            os.chown(lock_path, 999, 1000)
            os.chmod(lock_path, 0o600)
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            print('Skipped: an experiment or observer is active')
            return
        if not check_idle(DATA):
            print('Skipped: active or unresolved work; nothing restarted')
            return
        original = config.read_text()
        updated = replace_image(original, digests[0])
        backup = DATA / 'update-backups' / (str(time.time_ns()) + '-' + revision[:12])
        backup.mkdir(parents=True, mode=0o700)
        (backup / 'compose.yaml').write_text(original)
        (backup / 'deployment.json').write_text(json.dumps({
            'previous_image_id': current['Image'], 'next_digest': digests[0],
            'next_revision': revision, 'compose_path': str(config), 'project': project}, indent=2))
        for path in DATA.glob('*.sqlite'):
            with sqlite3.connect(path.resolve().as_uri() + '?mode=ro', uri=True) as source:
                with sqlite3.connect(backup / path.name) as target:
                    source.backup(target)
        try:
            atomic_write(config, updated)
            command(*compose, 'config', '-q')
            command(*compose, 'up', '-d', '--no-deps', 'terrarium')
            if not healthy(image['Id']):
                raise RuntimeError('New container failed health verification')
        except BaseException:
            # Pin the actual prior local image ID even if its old tag has moved.
            rollback = re.sub(r'^(\s+image:\s*)[^\n]+$',
                              lambda m: m[1] + current['Image'], original, flags=re.MULTILINE)
            atomic_write(config, rollback)
            command(*compose, 'up', '-d', '--no-deps', 'terrarium')
            if not healthy(current['Image']):
                raise RuntimeError('Update and rollback health checks failed; inspect app manually') from None
            print('Previous image restored; database snapshots retained at ' + str(backup))
            raise
        print('Updated Terrarium to ' + digests[0] + ' (source ' + revision + ')')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--bootstrap', action='store_true',
                        help='One-time update of older app: keep it idle and do not start runs')
    args = parser.parse_args()
    if os.geteuid() != 0:
        parser.error('Run on ZimaOS as root; Docker/Compose administration is required')
    os.umask(0o077)
    # Prevent overlapping timer/manual updates independently of inference locking.
    with (DATA / 'updater.lock').open('a+') as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            print('Another update check is already running')
            return
        update(args.bootstrap)


if __name__ == '__main__':
    main()
