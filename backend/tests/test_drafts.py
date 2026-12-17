import json
import pytest
from localpilot.drafts import validate


def source(content,name="test_x.py"):
    return json.dumps({"files":[{"name":name,"content":content}]})


def test_repair():
    data=json.loads(validate(source("'import pytest\ndef test_ok(): assert 1")))
    assert data["files"][0]["content"].startswith("import pytest")


def test_no_execution():
    assert "raise" in validate(source("raise RuntimeError()"))
    with pytest.raises(SyntaxError):
        validate(source("if :"))
    with pytest.raises(ValueError):
        validate(source("1","../x.py"))
    with pytest.raises(ValueError):
        validate(source("oops","data.json"))
