import asyncio
import pytest
from localpilot.tools import Action,execute_tool


def test_actions():
    def run(name,arg="",permission="ReadOnly"):
        return asyncio.run(execute_tool(Action(name=name,argument=arg),permission))
    assert run("search_text","execute_tool")["value"]
    assert not run("run_tests")["success"]
    assert not run("run_terminal","python --version && other","Agent")["success"]
    assert run("run_terminal","python --version","Agent")["success"]
    with pytest.raises(ValueError):
        Action(name="delete")
    assert not run("read_file","../../bad")["success"]
