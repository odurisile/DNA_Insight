"""DNA-02 tests with invented labels and no uploaded genotype data."""

import pytest

from app import app
from inheritance.chromosomes import LENGTHS
from inheritance.segments import summarize_segments

URL = "/inheritance/segments"


def genome(build="GRCh38"):
    def phase(label):
        return [
            dict(chromosome=c, start=0, end=LENGTHS[build][c],
                 ancestry=label, confidence=0.8)
            for c in range(1, 23)
        ]

    return dict(build=build, maternal=phase("A"), paternal=phase("B"))


@pytest.mark.parametrize("build", ["GRCh37", "GRCh38"])
def test_length_weighting_across_both_phases(build):
    data = genome(build)
    assert set(LENGTHS[build]) == set(range(1, 23))
    length = sum(LENGTHS[build].values())
    # A single low-confidence interval contributes its full physical length.
    first = data["maternal"][0]
    data["maternal"][:1] = [
        dict(first, start=7, confidence=1),
        dict(first, end=7, ancestry="B", confidence=0, build=build),
    ]
    data["paternal"].reverse()
    result = summarize_segments(data)
    assert result["build"] == build
    assert result["total_bp"] == 2 * length
    assert result["maternal"] == pytest.approx({"A": 1 - 7 / length, "B": 7 / length})
    assert result["paternal"] == {"B": 1}
    assert result["fractions"] == pytest.approx(
        {"A": (length - 7) / (2 * length), "B": (length + 7) / (2 * length)},
        abs=1e-15, rel=1e-15,
    )


def test_single_base_at_chromosome_end():
    data = genome()
    last = data["paternal"].pop()
    split = last["end"] - 1
    data["paternal"].extend([dict(last, end=split), dict(last, start=split, ancestry="C")])
    result = summarize_segments(data)
    assert result["fractions"]["C"] == pytest.approx(1 / result["total_bp"])


@pytest.mark.parametrize("field,values", [
    ("chromosome", [0, 23, "X", "1", True, 1.0]),
    ("start", [-1, 1, False, 0.0, "0", None]),
    ("end", [0, -1, True, "1", 1.5, None]),
    ("confidence", [True, "0.5", None, -0.01, 1.01, float("nan"), float("inf")]),
    ("ancestry", ["", "  ", False, None, 1, []]),
    ("build", ["GRCh37", "unknown", None]),
])
def test_invalid_segment_fields(field, values):
    for value in values:
        data = genome()
        data["paternal"][0][field] = value
        with pytest.raises(ValueError):
            summarize_segments(data)


@pytest.mark.parametrize("field", ["chromosome", "start", "end", "ancestry", "confidence"])
def test_missing_segment_field(field):
    data = genome()
    del data["maternal"][0][field]
    with pytest.raises(ValueError):
        summarize_segments(data)


@pytest.mark.parametrize("phase", ["maternal", "paternal"])
@pytest.mark.parametrize("offset", [-1, 1])
def test_internal_overlap_or_gap(phase, offset):
    data = genome()
    segment = data[phase].pop()
    data[phase].extend([dict(segment, end=100), dict(segment, start=100 + offset)])
    with pytest.raises(ValueError):
        summarize_segments(data)


@pytest.mark.parametrize("build", ["GRCh37", "GRCh38"])
@pytest.mark.parametrize("offset", [-1, 1])
def test_missing_tail_or_overrun(build, offset):
    data = genome(build)
    data["maternal"][10]["end"] += offset
    with pytest.raises(ValueError):
        summarize_segments(data)


@pytest.mark.parametrize("build", ["GRCh37", "GRCh38"])
def test_segment_endpoint_and_legacy_simulation(build):
    client = app.test_client()
    response = client.post(URL, json=genome(build))
    assert response.status_code == 200
    assert response.get_json()["build"] == build
    assert response.get_json()["fractions"] == {"A": 0.5, "B": 0.5}
    assert client.get(URL).status_code == 405
    legacy = client.post("/inheritance/simulate", json={
        "parent_a": [["A"], ["A"]], "parent_b": [["B"], ["B"]],
    })
    assert legacy.status_code == 200
    assert legacy.get_json()["fractions"] == {"A": 0.5, "B": 0.5}


@pytest.mark.parametrize("invalid", [
    [], {}, {"build": "hg38"}, {"build": []}, {"maternal": None},
    {"maternal": []}, {"paternal": {}}, {"paternal": [None]},
])
def test_invalid_request_structure(invalid):
    payload = {**genome(), **invalid} if invalid else invalid
    response = app.test_client().post(URL, json=payload)
    assert response.status_code == 400
    assert response.get_json()["error"]


def test_invalid_json():
    response = app.test_client().post(URL, data="{", content_type="application/json")
    assert response.status_code == 400
    assert response.get_json()["error"]


def test_invalid_coverage_and_builds_through_flask():
    client = app.test_client()
    missing = genome()
    missing["paternal"].pop(12)
    duplicate = genome()
    duplicate["maternal"].append(duplicate["maternal"][5])
    mixed = genome()
    mixed["paternal"][6]["build"] = "GRCh37"
    wrong_lengths = genome()
    wrong_lengths["maternal"] = genome("GRCh37")["maternal"]
    for payload in (missing, duplicate, mixed, wrong_lengths):
        response = client.post(URL, json=payload)
        assert response.status_code == 400
        assert response.get_json()["error"]

@pytest.mark.parametrize("build,span,first,last", [
    ("GRCh37", 2881033286, 249250621, 51304566),
    ("GRCh38", 2875001522, 248956422, 50818468),
])
def test_reference_spans_and_retained_metadata(build, span, first, last):
    from inheritance.segments import PhasedGenome

    data = genome(build)
    parsed = PhasedGenome.parse(data)
    assert len(parsed.maternal) == len(parsed.paternal) == 22
    assert parsed.maternal[0].end == first
    assert parsed.paternal[-1].end == last
    assert parsed.maternal[0].build == build
    assert parsed.paternal[-1].confidence == 0.8
    assert summarize_segments(data)["total_bp"] == 2 * span


def test_ambiguous_metadata_and_reversed_interval():
    for extra in [dict(start=9, end=8), dict(reference_build="GRCh37")]:
        data = genome()
        data["maternal"][0].update(extra)
        with pytest.raises(ValueError):
            summarize_segments(data)
