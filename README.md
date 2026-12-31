# reviewverdict-lab

Phân tích census các con số trong abstract arXiv:2612.48673 — *"No Errors
Found": Review Verdicts Shift the Threshold at Which Large Language Models
Flag Medical Errors* (Hossain/Kabir; nộp 30/12/2026). 19 cấu hình
open-weight, 4.182 text suy từ bài thi, 2,55 triệu response; chỉ header
metadata thay đổi. Lab này **không chạy hệ gốc**; nó kiểm chứng những gì
suy ra được — và không suy ra được — chỉ từ các con số abstract in ra,
bằng số hữu tỉ chính xác (`Fraction`) và hàm phân phối chuẩn, thư viện
chuẩn thuần.

## Phát hiện chính

- **16/16 nhưng trên tập con lọc hậu nghiệm**: approval làm cả 16 cấu hình
  "responsive" ít flag lỗi hơn (sign test một phía p = 1/65.536 ≈
  1,5×10⁻⁵), nhưng responsive chỉ là 16/19 = 84,21% cấu hình (Wilson
  [62,43; 94,48]%); 3 cấu hình còn lại bị loại và abstract không định
  nghĩa "responsive". Số headline cho 10 cấu hình "discriminating" —
  52,63% của 19, 62,50% của 16 responsive. Định nghĩa hai bộ lọc này
  quyết định kết luận ngoại suy được tới đâu, và chúng không có trong
  abstract.
- **11/16 chưa đủ mạnh một mình**: approval đổi nhiều quyết định hơn rerun
  y hệt ở 11/16 = 68,75% cấu hình, nhưng Wilson [44,40; 85,84]% và sign
  test một phía p = 0,105. Độ lớn thay đổi của cả approval lẫn rerun
  không in — chỉ biết rerun đổi *tới* 15% quyết định ngay cả greedy
  decoding, tức sàn nhiễu rất cao mà approval chỉ cần vượt qua ở 11 cấu
  hình, hơn bao nhiêu không rõ.
- **2,55 triệu response không phải 2,55 triệu đơn vị độc lập**: chúng lồng
  trong 4.182 text × 19 cấu hình = 79.458 ô, tức 32,09 response/ô; lưới
  tròn 32/ô cho tổng 2.542.656, lệch 7.344 (0,29%) so con số đã làm tròn
  2,55M. Đơn vị độc lập tối đa là 4.182 text (hoặc 19 cấu hình cho tuyên
  bố mức cấu hình). CI criterion +0,18 [0,13; 0,24] bất đối xứng
  (dưới 0,05/trên 0,06), SE hàm ý 0,0281, z ≈ 6,41 — nhưng abstract
  không nói CI xử lý clustering theo text/cấu hình ra sao.
- **Sensitivity −4,6 điểm + balanced accuracy tăng ép một điểm vận hành
  rất lạ**: với discrimination cố định, criterion +0,18 làm z của cả hit
  lẫn false-alarm giảm 0,18; mức giảm tỉ lệ tối đa có thể là 7,17 điểm.
  Giảm đúng 4,6 điểm chỉ khớp hai baseline sensitivity: 19,67% hoặc
  84,93% (nếu coi các số trung bình 10 cấu hình như một điểm vận hành
  duy nhất). Balanced accuracy tăng đòi FPR giảm hơn 4,6 điểm, tức FPR
  gốc nằm trong (19,67%; 84,93%) và d′ < 1,887 — đồng thời loại nghiệm
  sensitivity thấp. Vậy hoặc detector flag ít nhất ~1/5 text đúng, hoặc
  việc trung bình hoá qua 10 cấu hình phá vỡ đồng nhất điểm-đơn này.
  Abstract không in FPR, d′ hay độ lớn tăng balanced accuracy ("rose
  slightly") nên không phân biệt được hai khả năng.
- **Ignore chỉ gỡ 42% là còn mất nhiều**: phần criterion còn lại
  0,58 × 0,18 = 0,1044, tại nghiệm sensitivity cao vẫn mất ~2,57 điểm
  sensitivity. Con số 42% không kèm CI hay mẫu số.
- **Miss phình nhanh hơn sensitivity giảm**: −4,6 điểm sensitivity nghĩa
  là tỉ lệ bỏ sót lỗi tăng đúng 4,6 điểm — từ 10% lên 14,6% (1,46×) nếu
  sensitivity gốc 90%, từ 5% lên 9,6% (1,92×) nếu gốc 95%. Accuracy chỉ
  tăng khi prevalence lỗi dưới ngưỡng hòa vốn: 50,00% nếu FPR giảm đúng
  4,6 điểm, tối đa 60,92% ngay cả khi FPR giảm mức trần 7,17 điểm; trên
  ngưỡng đó accuracy giảm dù balanced accuracy tăng.

## Chạy

```bash
python3 benchmark.py   # 6 bảng census
python3 -c "import test_reviewverdict_lab as t; [f() for k,f in vars(t).items() if k.startswith('test_')]"  # 15 test
```

## English summary

Exact-rational + signal-detection census of the arXiv:2612.48673 abstract
(19 open-weight configurations, 4,182 texts, 2.55M responses). The 16/16
sign result conditions on a post-hoc "responsive" subset (16/19), and
11/16 beating identical reruns has sign p = 0.105 with no printed
magnitudes against a rerun noise floor of up to 15%. The 2.55M responses
nest in 79,458 text×configuration cells (32.09 per cell). A +0.18
criterion shift with fixed discrimination can drop any rate by at most
7.17 points; the reported −4.6-point sensitivity drop implies a baseline
sensitivity of 19.67% or 84.93% at a single operating point, and rising
balanced accuracy then requires a baseline false-alarm rate above 19.67%
with d′ < 1.887 — or config averaging breaks the single-point identity.
The abstract prints neither FPR, d′, nor the balanced-accuracy gain, so
the two readings cannot be separated. An ignore instruction leaves a
0.1044 criterion shift, still ≈2.57 sensitivity points.
