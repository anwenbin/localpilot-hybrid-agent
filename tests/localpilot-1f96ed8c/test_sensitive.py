from localpilot.policy import sensitive
def test_sensitive_password():
    assert sensitive('password=demo') is True
def test_sensitive_hello_world():
    assert sensitive('hello world') is False
