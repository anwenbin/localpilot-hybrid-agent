import pytest
from localpilot.policy import route

def test_route_economy():
    assert route("Economy", []) == "L1"