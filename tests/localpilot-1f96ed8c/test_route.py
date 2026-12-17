from localpilot.policy import route
def test_economy_route():
    assert route('Economy', []) == 'L1'
def test_local_only_route():
    assert route('Local Only', ['x','x'], allowed=True) == 'L5'
