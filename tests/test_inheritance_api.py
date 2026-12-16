import pytest

from app import app
from inheritance.model import simulate

URL = "/inheritance/simulate"
A = [["A", "A"], ["B", "B"]]
B = [["C", "C"], ["D", "D"]]
VALID = {"parent_a": A, "parent_b": B}


@pytest.fixture
def client():
    return app.test_client()


@pytest.mark.parametrize("probability", [0, 1])
def test_switch_boundaries(probability):
    result = simulate(A, B, probability, 42)
    for key, parent in [("maternal_or_parent_a", A), ("paternal_or_parent_b", B)]:
        first, second = result[key]
        assert first in {h[0] for h in parent}
        assert second in {h[1] for h in parent}
        assert (first != second) == bool(probability)


def test_shared_labels():
    parent = [["A", "B"], ["A", "B"]]
    assert simulate(parent, parent)["fractions"] == {"A": 0.5, "B": 0.5}


def test_registered_simulator(client):
    assert client.post(URL, json=VALID).get_json() == simulate(A, B)
    payload = dict(VALID, seed=17, switch_probability=0.3)
    for _ in range(2):
        response = client.post(URL, json=payload)
        assert response.status_code == 200
        assert response.get_json() == simulate(A, B, 0.3, 17)
    assert client.get(URL).status_code == 405


@pytest.mark.parametrize("payload", [
    [], {}, {"parent_a": A}, dict(VALID, parent_a=[["A"]]),
    dict(VALID, parent_b=["AA", "BB"]), dict(VALID, parent_a=[[], []]),
    dict(VALID, parent_a=[["A"], ["B", "B"]]),
    dict(VALID, parent_b=[["C"], ["D"]]),
    dict(VALID, parent_a=[[" ", "B"], ["A", "B"]]),
    dict(VALID, parent_b=[[1, "C"], ["D", "D"]]),
    *[dict(VALID, seed=s) for s in (True, 1.5, "1", None)],
    *[dict(VALID, switch_probability=p) for p in (False, -0.1, 1.1, "1", None)],
])
def test_bad_input(client, payload):
    response = client.post(URL, json=payload)
    assert response.status_code == 400
    assert response.get_json()["error"]


def test_bin_limit(client):
    for size, status in [(10000, 200), (10001, 400)]:
        parent = [["A"] * size] * 2
        assert client.post(URL, json=dict(parent_a=parent, parent_b=parent)).status_code == status


def test_invalid_body(client):
    for content_type in ["text/plain", "application/json"]:
        response = client.post(URL, data="{", content_type=content_type)
        assert response.status_code == 400
        assert response.get_json()["error"]


def test_existing_routes(client):
    assert client.get("/status").get_json() == {"status": "Backend running"}
    assert URL in client.get("/").get_json()["endpoints"]
    assert client.post("/generate_pdf", json={}).status_code == 400
    for path in ["/upload_parents", "/upload_dna"]:
        assert client.post(path).status_code == 400


def test_preflight(client):
    from app import allowed_origins
    if not allowed_origins:
        assert "Access-Control-Allow-Origin" not in client.options(URL).headers
        return
    origin = allowed_origins[0]
    response = client.options(URL, headers={
        "Origin": origin,
        "Access-Control-Request-Method": "POST",
        "Access-Control-Request-Headers": "Content-Type",
    })
    assert response.headers["Access-Control-Allow-Origin"] == origin
    assert "POST" in response.headers["Access-Control-Allow-Methods"]
