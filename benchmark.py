"""6 bảng census cho abstract arXiv:2612.48673. Chạy: python3 benchmark.py"""
from fractions import Fraction

import reviewverdict_lab as rv


def pct(fr, digits=2):
    return f"{100 * float(fr):.{digits}f}%"


print("== Bảng 1: tập con cấu hình (lọc hậu nghiệm) ==")
for name, fr in rv.subset_shares().items():
    print(f"  {name}: {fr} = {pct(fr)}")
print(f"  sign test 16/16 một phía p = {rv.sign_test_p(16, 16)} "
      f"= {float(rv.sign_test_p(16, 16)):.2e}")
print(f"  sign test 11/16 một phía p = {float(rv.sign_test_p(11, 16)):.4f}")
lo, hi = rv.wilson(11, 16)
print(f"  Wilson 11/16: [{100*lo:.2f}%; {100*hi:.2f}%]")
lo, hi = rv.wilson(16, 19)
print(f"  Wilson 16/19 responsive: [{100*lo:.2f}%; {100*hi:.2f}%]")

print("== Bảng 2: census response ==")
c = rv.responses_per_cell()
print(f"  ô text x cấu hình: {c['cells']:,}")
print(f"  response/ô: {float(c['per_cell']):.4f}; /cấu hình: "
      f"{float(c['per_config']):,.1f}; /text: {float(c['per_text']):.2f}")
print(f"  lưới 32/ô cho tổng {c['grid32_total']:,}, lệch "
      f"{c['grid32_gap']:,} ({100*c['grid32_gap']/rv.RESPONSES:.2f}%) so 2,55M")
print(f"  đơn vị độc lập tối đa: {rv.TEXTS:,} text / {rv.CONFIGS} cấu hình, "
      f"không phải 2,55M")

print("== Bảng 3: CI criterion +0,18 ==")
s = rv.criterion_ci_stats()
print(f"  rộng {float(s['width']):.2f}, dưới {float(s['below']):.2f} / "
      f"trên {float(s['above']):.2f}, SE hàm ý {s['implied_se']:.4f}, "
      f"z hàm ý {s['implied_z']:.2f}")

print("== Bảng 4: SDT — sensitivity -4,6 điểm ép baseline nào ==")
print(f"  giảm tối đa có thể với shift 0,18: {rv.max_rate_drop_pp():.2f} điểm")
ba = rv.balanced_accuracy_condition()
z_low, z_high = ba["z_hit_solutions"]
h_low, h_high = ba["hit_rates"]
print(f"  hai nghiệm zH: {z_low:.4f} (H={100*h_low:.2f}%) và "
      f"{z_high:.4f} (H={100*h_high:.2f}%)")
print(f"  BA tăng <=> zF trong ({z_low:.4f}; {z_high:.4f}) <=> FPR gốc "
      f"trong ({100*h_low:.2f}%; {100*h_high:.2f}%)")
print(f"  => nghiệm H thấp bị loại; d' < {ba['dprime_max_if_high_hit']:.4f} "
      f"nếu BA thật sự tăng và các số là điểm ước lượng chung")

print("== Bảng 5: ignore gỡ 42% ==")
ig = rv.ignore_residual()
print(f"  gỡ {float(ig['removed_shift']):.4f}, còn "
      f"{float(ig['residual_shift']):.4f} criterion (58%)")
print(f"  sensitivity còn mất ~{ig['residual_sensitivity_drop_pp']:.2f} điểm "
      f"tại nghiệm H cao")

print("== Bảng 6: miss phình + prevalence hòa vốn accuracy ==")
for h in (50, 70, 80, 90, 95):
    before, after, ratio = rv.miss_inflation(h)
    print(f"  H gốc {h}%: miss {float(before):.1f}% -> {float(after):.1f}% "
          f"({float(ratio):.3f}x)")
for fa_drop in (Fraction(46, 10), Fraction(55, 10), Fraction(65, 10),
                Fraction(717, 100)):
    p = rv.accuracy_breakeven_prevalence(fa_drop)
    print(f"  FPR giảm {float(fa_drop):.2f} điểm: accuracy hòa vốn tại "
          f"prevalence lỗi {pct(p)} (trên đó accuracy giảm)")
