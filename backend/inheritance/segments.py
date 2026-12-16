"""Validate a synthetic phased autosomal genome and count physical spans."""

from collections import Counter
from dataclasses import dataclass

from .chromosomes import LENGTHS


@dataclass(frozen=True, slots=True)
class Segment:
    build: str
    chromosome: int
    start: int
    end: int
    ancestry: str
    confidence: float

    @classmethod
    def parse(cls, row, build):
        if not isinstance(row, dict) or row.keys() - cls.__annotations__.keys():
            raise ValueError("Expected a segment object with documented fields")
        if row.get("build", build) != build:
            raise ValueError("Segment build must match genome build")
        chrom = row.get("chromosome")
        if type(chrom) is not int or chrom not in LENGTHS[build]:
            raise ValueError("Expected an integer chromosome from 1 through 22")
        start, end = row.get("start"), row.get("end")
        if type(start) is not int or type(end) is not int:
            raise ValueError("Coordinates must be integers")
        if not 0 <= start < end <= LENGTHS[build][chrom]:
            raise ValueError(f"Invalid interval for {build} chromosome {chrom}")
        label = row.get("ancestry")
        if not isinstance(label, str) or not label.strip():
            raise ValueError("Expected a nonblank ancestry label")
        confidence = row.get("confidence")
        if type(confidence) not in (int, float) or not 0 <= confidence <= 1:
            raise ValueError("Confidence must be a number between 0 and 1")
        return cls(build, chrom, start, end, label, confidence)


def _phase(rows, build, side):
    if not isinstance(rows, list):
        raise ValueError(f"Expected a {side} array")
    segments = []
    for index, row in enumerate(rows):
        try:
            segments.append(Segment.parse(row, build))
        except ValueError as exc:
            raise ValueError(f"{side}[{index}]: {exc}") from exc

    segments.sort(key=lambda s: (s.chromosome, s.start))
    cursor = dict.fromkeys(LENGTHS[build], 0)
    for segment in segments:
        chrom = segment.chromosome
        expected = cursor[chrom]
        if segment.start != expected:
            problem = "gap" if segment.start > expected else "overlap"
            raise ValueError(f"{side} chromosome {chrom}: {problem}, expected start {expected}")
        cursor[chrom] = segment.end
    for chrom, size in LENGTHS[build].items():
        if cursor[chrom] != size:
            raise ValueError(f"{side} chromosome {chrom}: missing [{cursor[chrom]}, {size})")
    return tuple(segments)


@dataclass(frozen=True, slots=True)
class PhasedGenome:
    build: str
    maternal: tuple[Segment, ...]
    paternal: tuple[Segment, ...]

    @classmethod
    def parse(cls, data):
        if not isinstance(data, dict) or data.keys() != {"build", "maternal", "paternal"}:
            raise ValueError("Expected exactly build, maternal and paternal")
        build = data["build"]
        if not isinstance(build, str) or build not in LENGTHS:
            raise ValueError("Build must be GRCh37 or GRCh38")
        return cls(build, _phase(data["maternal"], build, "maternal"),
                   _phase(data["paternal"], build, "paternal"))


def _spans(segments):
    counts = Counter()
    for segment in segments:
        counts[segment.ancestry] += segment.end - segment.start
    return counts


def _fractions(counts):
    total = sum(counts.values())
    return {label: length / total for label, length in counts.items()}


def summarize_segments(data):
    genome = PhasedGenome.parse(data)
    maternal = _spans(genome.maternal)
    paternal = _spans(genome.paternal)
    combined = maternal + paternal
    return {
        "model": "Synthetic physical spans only. No calibrated ancestry inference.",
        "build": genome.build,
        "total_bp": sum(combined.values()),
        "fractions": _fractions(combined),
        "maternal": _fractions(maternal),
        "paternal": _fractions(paternal),
    }
