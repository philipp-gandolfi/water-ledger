"""A season's water ledger for one field, and a check on water-savings claims.

Applied water is what the farm puts on the field. Consumed water is what leaves the basin
through evapotranspiration (ET), which OpenET estimates from satellite data. Water applied but
not consumed returns to streams or groundwater, or runs off; reducing it can save nothing
for the basin.
"""

from __future__ import annotations

import csv
from dataclasses import dataclass
from pathlib import Path

INCH_PER_FOOT = 12.0


@dataclass(frozen=True)
class Season:
    field: str
    season: str
    acres: float
    applied_af: float  # acre-feet applied
    et_in: float  # actual evapotranspiration, inches, e.g. summed from OpenET monthly values
    precip_in: float
    effective_precip_share: float  # share of precipitation available to the crop, 0 to 1


@dataclass(frozen=True)
class Ledger:
    consumed_af: float
    consumed_from_applied_af: float
    not_consumed_af: float
    consumed_share_of_applied: float


def ledger(s: Season) -> Ledger:
    if not 0 <= s.effective_precip_share <= 1:
        raise ValueError("effective_precip_share must lie between 0 and 1")
    consumed = s.et_in / INCH_PER_FOOT * s.acres
    effective_precip = s.precip_in * s.effective_precip_share / INCH_PER_FOOT * s.acres
    from_applied = max(consumed - effective_precip, 0.0)
    from_applied = min(from_applied, s.applied_af)
    not_consumed = s.applied_af - from_applied
    share = from_applied / s.applied_af if s.applied_af else 0.0
    return Ledger(round(consumed, 1), round(from_applied, 1), round(not_consumed, 1), share)


def savings_claim(before: Season, after: Season) -> list[str]:
    """What changed for the basin when a farm says it saved water."""
    a, b = ledger(before), ledger(after)
    applied_cut = before.applied_af - after.applied_af
    consumed_cut = a.consumed_af - b.consumed_af
    notes = [
        f"Applied water changed by {-applied_cut:+,.1f} acre-feet; consumed water by "
        f"{-consumed_cut:+,.1f}."
    ]
    if applied_cut > 0 and consumed_cut <= 0:
        notes.append(
            "No consumptive savings: the field still evaporates as much. The cut came from water "
            "that used to return to the basin, so downstream users or the aquifer may lose it."
        )
    elif applied_cut > 0 and consumed_cut < applied_cut:
        notes.append(
            f"Only {consumed_cut:,.1f} acre-feet leave the basin less; the rest was water that "
            "used to return."
        )
    elif consumed_cut > 0:
        notes.append("Consumption fell: this is water the basin keeps.")
    if before.acres != after.acres:
        notes.append("The acreage changed: compare per acre, or the field is not the same.")
    return notes


def read(path: Path) -> list[Season]:
    with path.open(newline="") as handle:
        return [
            Season(
                field=r["field"],
                season=r["season"],
                acres=float(r["acres"]),
                applied_af=float(r["applied_af"]),
                et_in=float(r["et_in"]),
                precip_in=float(r["precip_in"]),
                effective_precip_share=float(r["effective_precip_share"]),
            )
            for r in csv.DictReader(handle)
        ]
