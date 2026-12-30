# Nhóm 8 – Mô phỏng đánh giá rủi ro tín dụng BNPL

Bài thực hành học phần Cấu trúc dữ liệu tài chính và giải thuật · BAF713_261_L12 · Nhóm 08.

Chương trình dùng dữ liệu giả lập để chấm điểm 5 hồ sơ, phân nhóm rủi ro và tính hạn mức còn lại. Nhóm dùng ví dụ An và Bình để phân biệt dư nợ, số tiền quá hạn và lịch sử trả trễ.

## Chọn cách chạy

- **Trình diễn giao diện web** — Tải toàn bộ kho bằng **Code → Download ZIP**, giải nén và chạy `app.py` theo hướng dẫn bên dưới. Giao diện cần máy chủ Python cục bộ.
- **Xem thuật toán và chạy kiểm thử** — Mở [CodeTong_Nhom08.ipynb](CodeTong_Nhom08.ipynb) trong Jupyter hoặc Google Colab rồi chạy các ô theo thứ tự. Notebook đã chứa dữ liệu mẫu và các tệp mã nguồn.

## Chạy trên máy tính

Dùng Python 3.10 trở lên. Giải nén thư mục, mở terminal trong thư mục chứa app.py, rồi chạy một trong các lệnh sau. Trên Windows có thể thay python bằng py, trên macOS hoặc Linux có thể dùng python3. Chỉ dùng thư viện chuẩn.

- `python app.py` mở giao diện tại http://127.0.0.1:8765/ trên máy cá nhân. Giữ terminal đang chạy, bấm Ctrl+C để dừng. Nếu trình duyệt chưa mở, truy cập địa chỉ trên. Máy chủ chỉ phục vụ phiên demo cục bộ.
- `python xuat.py` ghi lại ket_qua.csv cho 5 hồ sơ gốc.
- `python -m unittest -v` chạy 30 phương thức kiểm thử trong test_bnpl.py.
- `python benchmark.py` đo lại thời gian dựng chỉ mục và tra cứu theo mã cuối. Số đo thay đổi theo môi trường.
- `python bnpl.py` in đầy đủ kết quả dạng JSON.

## Trình tự demo

1. Xem KH003, sau đó bấm Dữ liệu đầu vào. So sánh 1 kỳ trả trễ trong 6 kỳ với kết quả 78 điểm, rủi ro trung bình. Đơn 5 triệu vượt 2,67 triệu còn lại.
2. Mở lịch của An và Bình. Chuyển từ 31/03 sang 02/04. Kiểm tra cả nợ quá hạn lẫn số kỳ từng trả trễ.
3. Chọn Thêm hồ sơ. Thử KH006, thu nhập 10, đơn 1, tổng kỳ đã trả 3, kỳ trễ 5, dư nợ 0,4. Sửa kỳ trễ thành 1 và nhập 0,1 cho nghĩa vụ trả nợ tháng. DTI khi đó là 1%.
4. Xuất CSV trước khi nạp lại mẫu hoặc tải lại trang. Hồ sơ mới chỉ nằm trong bộ nhớ của tab hiện tại. Mã không được trùng. Giao diện dùng triệu đồng, dấu phẩy hoặc chấm thập phân, không có dấu tách hàng nghìn.

## Dữ liệu và kết quả

khach_hang.csv giữ 5 hồ sơ gốc của nhóm. Cột Monthly_Debt_Obligation để trống vì chưa có thông tin. Không dùng dư nợ thay nghĩa vụ trả tháng. lich_tra.json là tình huống riêng, năm 2026 chỉ để chạy ví dụ. Mỗi kỳ gồm ngày hạn, gốc phải trả theo đồng và các cặp ngày thu, số tiền. Mỗi cặp là một phần tiền đã phân bổ cho kỳ đó. Ngày ở định dạng YYYY-MM-DD. Không cộng lại lịch này vào 5 hồ sơ mẫu.

Điểm cao thuận lợi hơn. Làm tròn nửa lên một lần sau khi cộng. Chưa có kỳ hoàn tất thì REVIEW. Dữ liệu lỗi thì INVALID_DATA. Nhóm rủi ro cao có hạn mức bằng 0. Từ 75 điểm nhưng đã trễ 1 hoặc 2 kỳ và không vướng chặn thì xếp trung bình. Khi có xác nhận quá hạn, hàm from_orders tạm khóa hạn mức còn lại. Năm dòng gốc chỉ trả về hạn mức theo công thức, chưa kiểm tra quá hạn đang mở. Kết quả chỉ minh họa, không phê duyệt tín dụng.
