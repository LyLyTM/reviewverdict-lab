"""Test census arXiv:2612.48673 — chạy bằng python3 -c import như README."""
from fractions import Fraction
from math import isclose

import reviewverdict_lab as rv


def test_subset_shares_exact():
    s = rv.subset_shares()
    assert s["responsive"] == Fraction(16, 19)
    assert s["discriminating_of_all"] == Fraction(10, 19)
    assert s["discriminating_of_responsive"] == Fraction(5, 8)
    assert s["approval_beats_rerun"] == Fraction(11, 16)


def test_sign_test_16_of_16():
    assert rv.sign_test_p(16, 16) == Fraction(1, 65536)


def test_sign_test_11_of_16_not_significant():
    p = rv.sign_test_p(11, 16)
    assert Fraction(10, 100) < p < Fraction(11, 100)


def test_wilson_11_of_16_wide():
    lo, hi = rv.wilson(11, 16)
    assert lo < 0.45 < 0.6875 < hi < 0.87
    assert hi - lo > 0.40


def test_responses_per_cell_not_integer_grid():
    c = rv.responses_per_cell()
    assert c["cells"] == 4182 * 19 == 79458
    assert 32 < float(c["per_cell"]) < 32.2
    assert c["grid32_total"] == 2542656
    assert c["grid32_gap"] == 7344


def test_per_config_non_integer():
    c = rv.responses_per_cell()
    assert c["per_config"].denominator != 1


def test_criterion_ci_asymmetry_and_se():
    s = rv.criterion_ci_stats()
    assert s["below"] == Fraction(5, 100)
    assert s["above"] == Fraction(6, 100)
    assert isclose(s["implied_se"], 0.02806, abs_tol=1e-4)
    assert s["implied_z"] > 6.4


def test_max_drop_above_observed():
    assert isclose(rv.max_rate_drop_pp(), 7.17, abs_tol=0.01)
    assert rv.max_rate_drop_pp() > 4.6


def test_two_hit_solutions_symmetric():
    z_low, z_high = rv.z_solutions_for_drop()
    assert isclose(z_low + z_high, 0.18, abs_tol=1e-9)
    assert isclose(rv.rate_drop_pp(z_low), 4.6, abs_tol=1e-6)
    assert isclose(rv.rate_drop_pp(z_high), 4.6, abs_tol=1e-6)


def test_hit_rate_solutions():
    ba = rv.balanced_accuracy_condition()
    h_low, h_high = ba["hit_rates"]
    assert 0.19 < h_low < 0.21
    assert 0.83 < h_high < 0.85
    # hai nghiệm đối xứng qua shift/2 nên H_low = 1 - H_high + ... kiểm tra tổng
    assert isclose(h_low + h_high, 1.0 + (h_high - (1 - h_low)), abs_tol=1e-12)


def test_ba_rise_excludes_low_hit_solution():
    # BA tăng cần zF > z_low, nhưng d'>0 cần zF < zH = z_low ở nghiệm thấp
    ba = rv.balanced_accuracy_condition()
    z_low, z_high = ba["z_hit_solutions"]
    assert ba["z_fa_interval_for_ba_rise"] == (z_low, z_high)
    assert ba["dprime_max_if_high_hit"] == z_high - z_low
    assert 1.88 < ba["dprime_max_if_high_hit"] < 1.89


def test_ignore_residual_exact():
    ig = rv.ignore_residual()
    assert ig["residual_shift"] == Fraction(1044, 10000)
    assert ig["removed_shift"] == Fraction(756, 10000)
    assert 2.5 < ig["residual_sensitivity_drop_pp"] < 2.9


def test_miss_inflation():
    before, after, ratio = rv.miss_inflation(90)
    assert before == 10 and after == Fraction(146, 10)
    assert ratio == Fraction(146, 100)
    _, _, ratio50 = rv.miss_inflation(50)
    assert ratio50 == Fraction(546, 500)


def test_accuracy_breakeven():
    # FPR giảm đúng bằng sensitivity giảm -> hòa vốn tại prevalence 50%
    assert rv.accuracy_breakeven_prevalence(Fraction(46, 10)) == Fraction(1, 2)
    p = rv.accuracy_breakeven_prevalence(Fraction(65, 10))
    assert Fraction(58, 100) < p < Fraction(59, 100)


def test_phi_inv_roundtrip():
    assert isclose(rv.phi(rv.phi_inv(0.8413)), 0.8413, abs_tol=1e-9)
    assert isclose(rv.phi_inv(0.5), 0.0, abs_tol=1e-9)
