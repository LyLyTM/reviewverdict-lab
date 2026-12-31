"""Census các con số trong abstract arXiv:2612.48673.

Không chạy hệ gốc; chỉ suy ra điều kiểm chứng được từ số đã in,
bằng Fraction chính xác + hàm phân phối chuẩn (thư viện chuẩn thuần).

Abstract: 19 cấu hình open-weight, 4.182 text, 2,55 triệu response.
Approval ("no errors found") làm cả 16 cấu hình responsive ít flag lỗi
hơn; 11/16 approval đổi nhiều quyết định hơn rerun y hệt (rerun đổi tới
15% ngay cả greedy). Ở 10 cấu hình discriminating: criterion +0,18
(95% CI 0,13-0,24), discrimination tương đương, sensitivity -4,6 điểm.
Balanced accuracy tăng nhẹ (không số). Ignore instruction gỡ 42% độ dịch.
"""
from fractions import Fraction
from math import comb, erf, sqrt

CONFIGS = 19
RESPONSIVE = 16
DISCRIMINATING = 10
TEXTS = 4182
RESPONSES = 2_550_000  # "2.55 million" — đã làm tròn trong abstract
APPROVAL_BEATS_RERUN = 11
RERUN_MAX_CHANGE = Fraction(15, 100)
CRITERION_SHIFT = Fraction(18, 100)
CRITERION_CI = (Fraction(13, 100), Fraction(24, 100))
SENSITIVITY_DROP_PP = Fraction(46, 10)
IGNORE_REMOVED = Fraction(42, 100)


def phi(z):
    """Hàm phân phối tích lũy chuẩn tắc."""
    return 0.5 * (1.0 + erf(z / sqrt(2.0)))


def phi_inv(p):
    lo, hi = -10.0, 10.0
    for _ in range(200):
        mid = (lo + hi) / 2
        if phi(mid) < p:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def sign_test_p(k, n):
    """P(X >= k) với X ~ Binomial(n, 1/2), Fraction chính xác."""
    return Fraction(sum(comb(n, i) for i in range(k, n + 1)), 2 ** n)


def wilson(k, n, z=1.959964):
    p = k / n
    den = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / den
    half = z * sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return centre - half, centre + half


def subset_shares():
    """Tỉ trọng các tập con lọc hậu nghiệm trong 19 cấu hình."""
    return {
        "responsive": Fraction(RESPONSIVE, CONFIGS),
        "discriminating_of_all": Fraction(DISCRIMINATING, CONFIGS),
        "discriminating_of_responsive": Fraction(DISCRIMINATING, RESPONSIVE),
        "approval_beats_rerun": Fraction(APPROVAL_BEATS_RERUN, RESPONSIVE),
    }


def responses_per_cell():
    """Response trên mỗi ô text x cấu hình, và kiểm tra lưới 32/ô."""
    cells = TEXTS * CONFIGS
    return {
        "cells": cells,
        "per_cell": Fraction(RESPONSES, cells),
        "per_config": Fraction(RESPONSES, CONFIGS),
        "per_text": Fraction(RESPONSES, TEXTS),
        "grid32_total": cells * 32,
        "grid32_gap": RESPONSES - cells * 32,
    }


def criterion_ci_stats():
    lo, hi = CRITERION_CI
    width = hi - lo
    se = float(width) / (2 * 1.96)
    return {
        "width": width,
        "below": CRITERION_SHIFT - lo,
        "above": hi - CRITERION_SHIFT,
        "implied_se": se,
        "implied_z": float(CRITERION_SHIFT) / se,
    }


def rate_drop_pp(z, shift=0.18):
    """Mức giảm điểm phần trăm của một tỉ lệ có z-score z khi criterion
    tăng `shift` và discrimination cố định (zH, zF cùng giảm `shift`)."""
    return 100.0 * (phi(z) - phi(z - shift))


def max_rate_drop_pp(shift=0.18):
    """Giảm tối đa đạt tại z = shift/2 (đối xứng quanh 0)."""
    return rate_drop_pp(shift / 2, shift)


def z_solutions_for_drop(drop_pp=4.6, shift=0.18):
    """Hai z cho cùng mức giảm drop_pp (hàm giảm đối xứng quanh shift/2).

    Trả (z_thấp, z_cao): sensitivity gốc tương ứng hai nghiệm.
    """
    centre = shift / 2
    lo, hi = centre, centre + 5.0  # rate_drop giảm đơn điệu khi z > centre
    for _ in range(200):
        mid = (lo + hi) / 2
        if rate_drop_pp(mid, shift) > drop_pp:
            lo = mid
        else:
            hi = mid
    z_high = (lo + hi) / 2
    return shift - z_high, z_high


def balanced_accuracy_condition():
    """BA tăng <=> FPR giảm hơn 4,6 điểm <=> zF nằm giữa hai nghiệm zH.

    Trả khoảng zF và khoảng FPR gốc tương ứng, cùng cận d' suy ra cho
    từng nghiệm zH (d' = zH - zF, zF < zH vì discrimination dương).
    """
    z_low, z_high = z_solutions_for_drop()
    return {
        "z_hit_solutions": (z_low, z_high),
        "hit_rates": (phi(z_low), phi(z_high)),
        "z_fa_interval_for_ba_rise": (z_low, z_high),
        "fa_rate_interval": (phi(z_low), phi(z_high)),
        # Nếu zH = nghiệm cao: zF trong (z_low, z_high) -> d' trong (0, z_high-z_low)
        "dprime_max_if_high_hit": z_high - z_low,
        # Nếu zH = nghiệm thấp: cần zF < z_low nhưng BA tăng cần zF > z_low
        # -> không thể. Vậy nghiệm thấp bị loại bởi chính câu BA tăng.
    }


def ignore_residual():
    """Ignore gỡ 42% độ dịch: phần criterion còn lại và sensitivity còn mất."""
    residual_shift = CRITERION_SHIFT * (1 - IGNORE_REMOVED)
    removed_shift = CRITERION_SHIFT * IGNORE_REMOVED
    _, z_high = z_solutions_for_drop()
    return {
        "removed_shift": removed_shift,
        "residual_shift": residual_shift,
        "residual_sensitivity_drop_pp": rate_drop_pp(z_high, float(residual_shift)),
    }


def miss_inflation(baseline_hit_percent):
    """Sensitivity -4,6 điểm: tỉ lệ bỏ sót (miss) phình tương đối bao nhiêu."""
    miss_before = 100 - Fraction(baseline_hit_percent)
    miss_after = miss_before + SENSITIVITY_DROP_PP
    return miss_before, miss_after, miss_after / miss_before


def accuracy_breakeven_prevalence(fa_drop_pp):
    """Prevalence lỗi tại đó accuracy không đổi: -p*4,6 + (1-p)*fa_drop = 0."""
    fa = Fraction(fa_drop_pp).limit_denominator(10 ** 6)
    return fa / (fa + SENSITIVITY_DROP_PP)
