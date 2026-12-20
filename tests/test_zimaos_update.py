import importlib.util
from pathlib import Path
import sqlite3

import pytest

spec = importlib.util.spec_from_file_location('update_zimaos', Path(__file__).parents[1] / 'scripts/update_zimaos.py')
updater = importlib.util.module_from_spec(spec)
spec.loader.exec_module(updater)
DIGEST = updater.REPOSITORY + '@sha256:' + 'a' * 64


def test_image_replacement_preserves_existing_settings():
    text = 'name: existing\nservices:\n  terrarium:\n    image: old\n    ports: ["8787:8080"]\n    volumes: ["/DATA/AppData/terrarium:/data"]\n'
    result = updater.replace_image(text, DIGEST)
    assert result == text.replace('image: old', 'image: ' + DIGEST)
    with pytest.raises(ValueError):
        updater.replace_image(text + '    image: other\n', DIGEST)
    with pytest.raises(ValueError):
        updater.replace_image(text, 'other/repo:latest')


@pytest.mark.parametrize('status,expected', [('completed', True), ('queued', False), ('running', False), ('pausing', False)])
def test_idle_gate_checks_real_sqlite(tmp_path, status, expected):
    with sqlite3.connect(tmp_path / 'terrarium.sqlite') as db:
        db.execute('CREATE TABLE app_runs(status TEXT)')
        db.execute('INSERT INTO app_runs VALUES (?)', (status,))
    assert updater.check_idle(tmp_path) is expected


def test_unresolved_separate_live_batch_blocks_update(tmp_path):
    with sqlite3.connect(tmp_path / 'terrarium.sqlite') as db:
        db.execute('CREATE TABLE app_runs(status TEXT)')
    with sqlite3.connect(tmp_path / 'delivery.sqlite') as db:
        db.execute('CREATE TABLE inference_attempts(status TEXT)')
        db.execute("INSERT INTO inference_attempts VALUES ('dispatched')")
    assert not updater.check_idle(tmp_path)


def test_update_health_failure_rolls_back_image_and_retains_backups(tmp_path, monkeypatch):
    data = tmp_path / 'data'
    data.mkdir()
    with sqlite3.connect(data / 'terrarium.sqlite') as db:
        db.execute('CREATE TABLE app_runs(status TEXT)')
    compose = tmp_path / 'docker-compose.yaml'
    original = 'name: terrarium\nservices:\n  terrarium:\n    image: old:tag\n    ports: ["8787:8080"]\n'
    compose.write_text(original)
    old_id, new_id = 'sha256:' + '1' * 64, 'sha256:' + '2' * 64
    current = {'Image': old_id, 'Config': {'Labels': {
        'com.docker.compose.project.config_files': str(compose),
        'com.docker.compose.project': 'terrarium', 'com.docker.compose.service': 'terrarium'}},
        'Mounts': [{'Destination': '/data', 'Source': str(data)},
                   {'Destination': '/run/secrets/openrouter_api_key', 'RW': False}]}
    image = {'Id': new_id, 'RepoDigests': [DIGEST], 'Config': {'Labels': {
        'org.opencontainers.image.revision': 'b' * 40}}}
    commands = []
    def command(*args):
        commands.append(args)
        if args[-2:] == ('config', '--services'):
            return 'terrarium'
        if args[:3] == ('docker', 'exec', 'terrarium'):
            return 'supported'
        return ''
    monkeypatch.setattr(updater, 'DATA', data)
    monkeypatch.setattr(updater, 'inspect', lambda target: current if target == 'terrarium' else image)
    monkeypatch.setattr(updater, 'command', command)
    monkeypatch.setattr(updater, 'healthy', lambda expected: expected == old_id)
    monkeypatch.setattr(updater.os, 'chown', lambda *args: None)
    with pytest.raises(RuntimeError, match='health verification'):
        updater.update()
    assert 'image: ' + old_id in compose.read_text()
    assert 'ports: ["8787:8080"]' in compose.read_text()
    backups = list((data / 'update-backups').iterdir())
    assert len(backups) == 1
    assert (backups[0] / 'compose.yaml').read_text() == original
    assert (backups[0] / 'terrarium.sqlite').exists()
    assert sum(args[-4:] == ('up', '-d', '--no-deps', 'terrarium') for args in commands) == 2
