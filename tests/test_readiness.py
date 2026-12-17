import os
import subprocess
import sys
from pathlib import Path

import pytest

from terrarium.readiness import ReadinessError, check_readiness, read_api_key


def test_readiness_checks_secret_and_real_sqlite_writes_without_exposing_key(tmp_path):
    secret = tmp_path / "key"
    key = "fixture-value-not-a-real-api-key"
    secret.write_text(key + "\n")
    data = tmp_path / "data"
    data.mkdir()
    assert read_api_key(secret) == key
    result = check_readiness(secret, data)
    assert result == {"check": "offline_ready", "secret_file_readable": True,
                      "storage_writable": True, "network_requests": 0,
                      "key_validated_with_provider": False}
    assert key not in str(result)
    assert list(data.iterdir()) == []


@pytest.mark.parametrize("contents", ["", "a b", "a\nb", "x" * 4097])
def test_bad_secret_fails_without_echoing_contents(tmp_path, contents):
    secret = tmp_path / "key"
    secret.write_text(contents)
    with pytest.raises(ReadinessError, match="one nonempty value"):
        read_api_key(secret)


def test_missing_secret_or_storage_fails(tmp_path):
    with pytest.raises(ReadinessError, match="Cannot read"):
        check_readiness(tmp_path / "missing", tmp_path)
    secret = tmp_path / "key"
    secret.write_text("fixture-value")
    with pytest.raises(ReadinessError, match="Data directory"):
        check_readiness(secret, tmp_path / "missing-data")


def test_readiness_cli_prints_no_secret_and_imports_no_provider(tmp_path):
    secret = tmp_path / "key"
    secret.write_text("fixture-value-not-a-real-api-key")
    result = subprocess.run([sys.executable, "-c", "import sys; from terrarium.readiness import main; "
        "assert 'terrarium.providers.openrouter' not in sys.modules; main()",
        "--secret-file", str(secret), "--data-dir", str(tmp_path)],
        env={**os.environ, "PYTHONPATH": str(Path("src").resolve())},
        capture_output=True, text=True, timeout=10)
    assert result.returncode == 0, result.stderr
    assert "offline_ready" in result.stdout
    assert secret.read_text() not in result.stdout + result.stderr
