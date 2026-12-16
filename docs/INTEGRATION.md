# Inheritance API

Install the runtime and test dependencies from the repository root with
`python -m pip install -r requirements.txt`. Run `python -m pytest -q`.
Start Flask with `cd backend` followed by `python app.py`. From that directory,
`python -m inheritance.demo` also runs the model locally.

## DNA-01 simulation

POST JSON to `/inheritance/simulate` with synthetic labels only.

```json
{"parent_a":[["A","A"],["B","B"]],"parent_b":[["C","C"],["D","D"]],"seed":42,"switch_probability":0.05}
```

Each parent supplies two arrays. All four must have the same length from 1
through 10,000 and contain nonblank strings. The integer seed defaults to 0
and the switch probability defaults to 0.05 (inclusive range 0 to 1).
Invalid input returns HTTP 400 with an error string in the JSON field `error`.

The response contains `maternal_or_parent_a` and `paternal_or_parent_b`
(one inherited label per bin), `fractions` across both arrays and a `model`
description. Labels are caller-supplied. The server cannot verify their origin.
Do not submit genotype files or personal data.

## DNA-02 segment summary

POST JSON to `/inheritance/segments`. The object must have exactly three keys.

| Field | Required value |
| --- | --- |
| `build` | `GRCh37` or `GRCh38`, case sensitive |
| `maternal` | Array covering autosomes 1–22 once each on the maternal copy |
| `paternal` | Equivalent array on the paternal copy |

Each segment has these fields. Unknown fields are rejected.

| Field | Meaning |
| --- | --- |
| `chromosome` | Integer 1 through 22 |
| `start`, `end` | Integer bp offsets, zero-based, start included and end excluded. Require 0 ≤ start < end ≤ chromosome length. |
| `ancestry` | Nonblank synthetic label. Labels are case sensitive. |
| `confidence` | Finite number from 0 through 1. Retained as supplied and excluded from weighting. |
| `build` | Optional repeat of the top-level build. Must match exactly. |

Intervals may arrive unsorted. Adjacent intervals must touch exactly. Use
an explicit label such as `unknown` for an unassigned span. Its length
remains in the denominator. All coordinates inherit the declared build.
The API cannot detect mislabeled coordinates that satisfy all bounds.

Generate a complete synthetic request from the backend directory with
this Python example while Flask is running locally.

```python
import json
from urllib.request import Request, urlopen
from inheritance.chromosomes import LENGTHS

build = "GRCh38"
def phase(label):
    return [
        dict(chromosome=c, start=0, end=size, ancestry=label, confidence=0.8)
        for c, size in LENGTHS[build].items()
    ]

body = dict(build=build, maternal=phase("A"), paternal=phase("B"))
req = Request("http://127.0.0.1:5000/inheritance/segments",
              data=json.dumps(body).encode(), headers={"Content-Type": "application/json"})
with urlopen(req) as response:
    print(json.load(response))
```

HTTP 200 returns the following summary for this example.

```json
{
  "build": "GRCh38",
  "total_bp": 5750003044,
  "maternal": {"A": 1.0},
  "paternal": {"B": 1.0},
  "fractions": {"A": 0.5, "B": 0.5},
  "model": "Synthetic physical spans only. No calibrated ancestry inference."
}
```

Malformed JSON, inconsistent builds or invalid segments return HTTP 400
with an `error` string. No partial summaries are produced. For example,
removing the last paternal segment yields
`{"error":"paternal chromosome 22: missing [0, 50818468)"}`.
