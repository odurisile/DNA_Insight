from collections import Counter
from random import Random

def gamete(haplotypes: list[list[str]], switch_probability: float, rng: Random) -> list[str]:
    if len(haplotypes) != 2 or not haplotypes[0] or len(haplotypes[0]) != len(haplotypes[1]):
        raise ValueError("Two nonempty, equal-length phased haplotypes required")
    if not 0 <= switch_probability <= 1: raise ValueError("Invalid switch probability")
    if any(not isinstance(x, str) or not x.strip() for h in haplotypes for x in h):
        raise ValueError("Invalid label")
    state = rng.randrange(2)
    out = [haplotypes[state][0]]
    for i in range(1,len(haplotypes[0])):
        if rng.random() < switch_probability: state = 1-state
        out.append(haplotypes[state][i])
    return out

def simulate(parent_a: list[list[str]], parent_b: list[list[str]], switch_probability: float=0.05, seed: int=0) -> dict:
    rng=Random(seed)
    a=gamete(parent_a,switch_probability,rng); b=gamete(parent_b,switch_probability,rng)
    if len(a)!=len(b): raise ValueError("Parent chromosome lengths must match")
    counts=Counter(a+b)
    return {"maternal_or_parent_a":a,"paternal_or_parent_b":b,"fractions":{k:v/(len(a)+len(b)) for k,v in sorted(counts.items())},"model":"synthetic equal-width bins"}
