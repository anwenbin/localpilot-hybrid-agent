from pathlib import Path
import tempfile
import pytest


@pytest.fixture
def tmp_path():
    Path("data").mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(dir="data") as folder:
        yield Path(folder)

@pytest.fixture(autouse=True)
def isolated_store(tmp_path,monkeypatch):
    from localpilot import tasks
    monkeypatch.setattr(tasks,"DB",tmp_path/"tasks.sqlite")
    monkeypatch.setattr(tasks,"KEY",tmp_path/"token")
