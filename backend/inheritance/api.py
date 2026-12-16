from flask import Blueprint, jsonify, request

from .model import simulate
from .segments import summarize_segments

bp = Blueprint("inheritance", __name__, url_prefix="/inheritance")
MAX_BINS = 10_000


@bp.post("/segments")
def segments():
    try:
        result = summarize_segments(request.get_json(silent=True))
    except ValueError as exc:
        return jsonify(error=str(exc)), 400
    return jsonify(result)


def read_parent(data, key):
    parent = data.get(key)
    if not isinstance(parent, list) or len(parent) != 2:
        raise ValueError(f"{key} requires two phased haplotypes")
    if any(not isinstance(h, list) or len(h) > MAX_BINS for h in parent):
        raise ValueError(f"{key} requires arrays of at most {MAX_BINS} bins")
    return parent


@bp.post("/simulate")
def endpoint():
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify(error="JSON object required"), 400

    probability = data.get("switch_probability", 0.05)
    seed = data.get("seed", 0)
    # JSON booleans are Python int subclasses.
    if type(probability) not in (int, float) or type(seed) is not int:
        return jsonify(error="Expected numeric switch_probability and integer seed"), 400

    try:
        a = read_parent(data, "parent_a")
        b = read_parent(data, "parent_b")
        result = simulate(a, b, probability, seed)
    except ValueError as exc:
        return jsonify(error=str(exc)), 400
    return jsonify(result)
