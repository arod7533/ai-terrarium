"""Cross-process lock shared by inference entry points and the host updater."""
from contextlib import contextmanager
import fcntl
from pathlib import Path


class MaintenanceBusy(RuntimeError):
    pass


@contextmanager
def execution_lock(directory):
    with (Path(directory) / 'maintenance.lock').open('a+') as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_SH | fcntl.LOCK_NB)
        except BlockingIOError:
            raise MaintenanceBusy('An update is in progress; try again after it completes') from None
        try:
            yield
        finally:
            fcntl.flock(lock, fcntl.LOCK_UN)
