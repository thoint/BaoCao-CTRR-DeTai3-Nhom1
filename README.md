# Bài tập lớn Cấu trúc rời rạc – Đề tài 3

**Lập lộ trình xe quét rác đường phố đi qua mọi đoạn đường đúng một lần**
(Đường đi/chu trình Euler – thuật toán Hierholzer – bài toán người đưa thư Trung Hoa)

- Học phần: Cấu trúc rời rạc, UTH
- Nhóm: 01 (mã học phần 090512204402)
- Sinh viên thực hiện: Nguyễn Thế Thời
- Giảng viên: Bùi Trọng Hiếu

## Nội dung

Mạng đường được mô hình hoá thành đồ thị vô hướng có trọng số (đỉnh là giao lộ, cạnh là đoạn đường, trọng số là chiều dài km). Chương trình:

1. Đọc dữ liệu CSV và kiểm tra hợp lệ.
2. Kiểm tra điều kiện Euler theo bậc đỉnh và tính liên thông.
3. Dựng lộ trình bằng thuật toán Hierholzer.
4. Nếu không thoả điều kiện Euler: ghép cặp các đỉnh bậc lẻ bằng đường đi ngắn nhất (Floyd–Warshall, đối chiếu Dijkstra), nhân đôi cạnh rồi chạy lại Hierholzer.
5. Tính tổng quãng đường thực tế và phần trăm phải đi lại.

## Cấu trúc thư mục

```
euler_sweeper.py   Chương trình chính
data/              Dữ liệu: nodes.csv, edges_A.csv, edges_B.csv, edges_C.csv
out/               Kết quả chương trình sinh ra (hình, lộ trình, results.json)
docs/              BaoCao_DeTai3.docx, Slide_BaoCao_DeTai3.pptx, index.html (demo tương tác)
```

## Cách chạy

Yêu cầu Python 3.8 trở lên. Cài matplotlib nếu muốn vẽ hình (không bắt buộc):

```bash
pip install matplotlib
python euler_sweeper.py
```

Chương trình chạy 3 kịch bản và ghi kết quả vào thư mục `out/`.

## Định dạng dữ liệu (CSV, UTF-8, dòng đầu là tiêu đề)

- `nodes.csv`: `id,name,x,y` (giao lộ và toạ độ để vẽ hình).
- `edges_X.csv`: `u,v,length_km` (mỗi cạnh vô hướng ghi một lần).

## Kết quả tóm tắt

| Kịch bản | Số đỉnh lẻ | Kết luận | Tổng mạng | Phải đi | Đi lại thêm |
|---|---|---|---|---|---|
| A | 2 | Đường đi Euler | 68,7 km | 68,7 km | 0 % |
| B | 4 | Không thoả, nhân đôi cạnh | 73,7 km | 90,3 km | 16,6 km (22,5 %) |
| C | 6 | Không thoả, nhân đôi cạnh | 58,2 km | 67,7 km | 9,5 km (16,3 %) |

## Demo tương tác

Mở `docs/index.html` bằng trình duyệt: chọn kịch bản, bấm một giao lộ làm điểm xuất phát rồi cho xe chạy từng bước.
Nếu bật GitHub Pages (Settings → Pages → nhánh `main`, thư mục `/docs`), demo chạy trực tuyến tại:
`https://<tên-tài-khoản>.github.io/<tên-repo>/`
