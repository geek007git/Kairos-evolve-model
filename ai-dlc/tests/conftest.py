import uuid
from pathlib import Path


def pytest_configure(config):
    # Keep temp files inside this folder so tests do not depend on a shared system temp dir.
    if not config.option.basetemp:
        parent = Path(__file__).resolve().parent / ".tmp"
        parent.mkdir(exist_ok=True)
        config.option.basetemp = str(parent / uuid.uuid4().hex)
