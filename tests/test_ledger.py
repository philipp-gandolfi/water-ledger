import pytest

from water_ledger.cli import main
from water_ledger.ledger import Season, ledger, savings_claim


def s(
    applied: float, et: float, acres: float = 100, precip: float = 0, share: float = 0.5
) -> Season:
    return Season("F", "2026", acres, applied, et, precip, share)


def test_ledger_splits_applied_water() -> None:
    lg = ledger(s(applied=400, et=36, precip=12, share=0.5))
    assert lg.consumed_af == 300
    assert lg.consumed_from_applied_af == 250
    assert lg.not_consumed_af == 150


def test_consumed_from_applied_never_exceeds_applied() -> None:
    lg = ledger(s(applied=100, et=48))
    assert lg.consumed_from_applied_af == 100 and lg.not_consumed_af == 0


def test_less_applied_same_et_is_no_basin_saving() -> None:
    notes = savings_claim(s(400, 36), s(350, 36))
    assert any("No consumptive savings" in n for n in notes)


def test_lower_et_is_a_real_saving_and_acreage_change_flagged() -> None:
    notes = savings_claim(s(400, 36), s(300, 30, acres=90))
    assert any("Only" in n or "keeps" in n for n in notes)
    assert any("acreage changed" in n for n in notes)


def test_share_validated() -> None:
    with pytest.raises(ValueError):
        ledger(s(1, 1, share=1.5))


def test_demo(capsys) -> None:  # type: ignore[no-untyped-def]
    assert main(["demo"]) == 0
    assert "No consumptive savings" in capsys.readouterr().out
