import os
import sys
from pathlib import Path


def acquire():
    """Keep the handle open until exit. A second launch requests focus."""
    folder = Path(os.environ.get("LOCALAPPDATA") or Path.home() / ".cache") / "MesaDePrompts"
    folder.mkdir(parents=True, exist_ok=True)
    handle = (folder / "session.lock").open("a+b")
    signal = folder / "activate"
    handle.seek(0)
    try:
        if sys.platform == "win32":
            import msvcrt
            msvcrt.locking(handle.fileno(), msvcrt.LK_NBLCK, 1)
        else:
            import fcntl
            fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        signal.touch()
        handle.close()
        return None, signal
    return handle, signal
