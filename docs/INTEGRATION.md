# DNA-01 integration

Install the runtime and test dependencies from the repository root with
`python -m pip install -r requirements.txt`. Run `python -m pytest -q`.
Start Flask with `cd backend` followed by `python app.py`. From that directory,
`python -m inheritance.demo` also runs the model locally.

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
