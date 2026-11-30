"""Storage estimate (livrable L9): occurrences × logical row size, per MLD table."""

from __future__ import annotations

from dataclasses import dataclass

from .mld import Mld
from .model import VolumeSpec


@dataclass(frozen=True)
class TableEstimate:
    table: str
    row_size: int
    occurrences: int
    basis: str

    @property
    def volume(self) -> int:
        return self.row_size * self.occurrences


@dataclass(frozen=True)
class Estimate:
    horizon_years: int
    index_overhead: float
    tables: tuple[TableEstimate, ...]

    @property
    def data_volume(self) -> int:
        return sum(t.volume for t in self.tables)

    @property
    def total_volume(self) -> int:
        return round(self.data_volume * (1 + self.index_overhead))

    @property
    def occurrences(self) -> int:
        return sum(t.occurrences for t in self.tables)


def missing_and_unknown(mld: Mld, spec: VolumeSpec) -> tuple[list[str], list[str]]:
    declared = {t.table for t in spec.tables}
    tables = {t.name for t in mld.tables}
    return sorted(tables - declared), sorted(declared - tables)


def estimate(mld: Mld, spec: VolumeSpec) -> Estimate:
    """Estimate for every table of the MLD, in MLD order; tables must all be declared in ``spec``."""
    declared = {t.table: t for t in spec.tables}
    missing, unknown = missing_and_unknown(mld, spec)
    if missing or unknown:
        raise ValueError(f"volumes incomplets : manquantes {missing}, inconnues {unknown}")
    rows = tuple(
        TableEstimate(
            table=t.name,
            row_size=sum(c.size for c in t.columns),
            occurrences=declared[t.name].occurrences(spec.horizon_years),
            basis=declared[t.name].basis,
        )
        for t in mld.tables
    )
    return Estimate(spec.horizon_years, spec.index_overhead, rows)


def human_bytes(n: int) -> str:
    """French-style binary units (o, Ko, Mo, Go)."""
    value = float(n)
    for unit in ("o", "Ko", "Mo"):
        if value < 1024:
            return f"{value:.0f} {unit}" if unit == "o" else f"{value:.1f} {unit}".replace(".", ",")
        value /= 1024
    return f"{value:.2f} Go".replace(".", ",")
