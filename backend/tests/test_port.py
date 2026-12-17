import socket
import os
import pytest
from serve import bind


@pytest.mark.skipif(os.name!="nt",reason="Windows exclusive socket behavior")
def test_conflict():
    with socket.socket() as a,socket.socket() as b:
        bind(a,0)
        a.listen()
        bind(b,a.getsockname()[1])
        assert a.getsockname()!=b.getsockname()
        assert b.getsockname()[0]=="127.0.0.1"
