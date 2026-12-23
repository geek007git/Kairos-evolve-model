import uuid
from pathlib import Path

import pytest

from kairos_eval.engine import inspect_submission
from kairos_eval.store import Store


def pytest_configure(config):
    # Avoid colliding with a system-temp directory owned by another Windows run.
    # A unique workspace-owned path also keeps pytest cleanup within this project.
    if not config.option.basetemp:
        parent = Path(__file__).resolve().parents[1] / "artifacts" / "test-runs"
        parent.mkdir(parents=True, exist_ok=True)
        config.option.basetemp = str(parent / uuid.uuid4().hex)


@pytest.fixture
def workspace(tmp_path):
    source = tmp_path / "submission"
    source.mkdir()
    (source / "main.py").write_text("def greet(name):\n    return f'Hello {name}'\n", encoding="utf-8")
    (source / "README.md").write_text("# Service desk\nFor students waiting for tickets.\n", encoding="utf-8")
    store = Store(tmp_path / "workspace")
    submission = store.add_submission({"title": "Test project", "kind": "Software", "source": str(source),
                                       "problem": "Help students request a ticket", "ref": "main"})
    evaluation = inspect_submission(submission, "Checkpoint 3 · Final demo", store.root)
    store.save_evaluation(evaluation)
    return store, submission, evaluation

