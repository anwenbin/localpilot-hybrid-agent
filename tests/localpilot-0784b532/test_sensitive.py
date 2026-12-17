import pytest
from localpilot.policy import sensitive

def test_sensitive_password():
    assert sensitive("password=demo") is True