import pytest

from analytics import (
    align_series,
    calculate_base_100,
    calculate_period_return,
    calculate_relative_performance,
    max_price,
)


def make_rows(ticker, closes, start_day=1):
    return [
        {"date": f"2026-09-{start_day + i:02d}", "ticker": ticker, "close": close}
        for i, close in enumerate(closes)
    ]


def test_align_series_keeps_only_common_dates():
    # cas nominal
    instrument = make_rows("AAA", [10.0, 11.0, 12.0])
    benchmark = make_rows("BBB", [100.0, 101.0, 102.0], start_day=2)

    aligned_instrument, aligned_benchmark = align_series(instrument, benchmark)

    assert [row["date"] for row in aligned_instrument] == ["2026-09-02", "2026-09-03"]
    assert [row["date"] for row in aligned_benchmark] == ["2026-09-02", "2026-09-03"]


def test_calculate_period_return_matches_hand_calculation():
    # valeur connue : 266.2 / 250 - 1 = 6.48 %
    rows = make_rows("AAA", [250.0, 266.2])

    assert calculate_period_return(rows) == pytest.approx(6.48)


def test_calculate_relative_performance_is_instrument_minus_benchmark():
    # valeur connue, et le sens de la soustraction
    assert calculate_relative_performance(6.48, 2.15) == pytest.approx(4.33)
    assert calculate_relative_performance(-6.43, 3.39) == pytest.approx(-9.82)


def test_align_series_without_common_dates_returns_empty_lists():
    # cas limite : aucune date commune
    instrument = make_rows("AAA", [10.0, 11.0])
    benchmark = make_rows("BBB", [100.0, 101.0], start_day=10)

    assert align_series(instrument, benchmark) == ([], [])


def test_calculate_base_100_starts_at_100_and_keeps_the_return():
    # cas limite : le premier point vaut toujours 100
    rows = make_rows("AAA", [250.0, 255.0, 266.2])

    result = calculate_base_100(rows)

    assert result[0]["value"] == pytest.approx(100.0)
    assert result[-1]["value"] == pytest.approx(106.48)
    assert [row["ticker"] for row in result] == ["AAA", "AAA", "AAA"]


def test_max_price_nominal():
    resultat = max_price([10.0, 25.5, 18.0])
    assert resultat == pytest.approx(25.5)


def test_max_price_empty_raises():
    with pytest.raises(ValueError):
        max_price([])
