import pytest
from inheritance.model import simulate

def test_reproducible_and_conserved():
    a=[["A"]*10,["B"]*10]; b=[["C"]*10,["D"]*10]
    x=simulate(a,b,0.5,42)
    assert x==simulate(a,b,0.5,42)
    assert sum(x["fractions"].values())==pytest.approx(1)
    assert set(x["maternal_or_parent_a"]) <= {"A","B"}
    assert set(x["paternal_or_parent_b"]) <= {"C","D"}

def test_api():
    Flask = pytest.importorskip("flask").Flask
    from inheritance.api import bp
    app=Flask(__name__); app.register_blueprint(bp); client=app.test_client()
    assert client.post("/inheritance/simulate",json={"parent_a":[["A"],["B"]],"parent_b":[["C"],["D"]]}).status_code==200
    assert client.post("/inheritance/simulate",json={}).status_code==400
