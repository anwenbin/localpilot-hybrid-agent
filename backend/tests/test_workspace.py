from localpilot.workspace import Workspace
import pytest


def test_index(tmp_path):
    (tmp_path/"a.py").write_text("def example(): return 1\n")
    (tmp_path/"b.py").write_text("password='example'")
    db=tmp_path/"test.db"
    ws=Workspace(tmp_path,db)
    ws.index(["a.py","b.py"])
    assert [row[0] for row in Workspace(tmp_path,db).search("example")]==["a.py"]
    diff,key,updated=ws.preview("a.py","return 1","return 2")
    assert "+def example(): return 2" in diff
    assert (tmp_path/"a.py").read_text()!=updated
    with pytest.raises(SyntaxError):
        ws.preview("a.py","return 1","return ]")
