# Tết Của Chúng Ta 🌸

MVP website tạo cây mai/cây đào và gửi lời chúc Tết, xây dựng bằng Streamlit + Supabase.

## 1. Chuẩn bị

- Python 3.10 trở lên
- Tài khoản GitHub
- Tài khoản Supabase
- Tài khoản Streamlit Community Cloud

## 2. Tạo database Supabase

1. Tạo project tại https://supabase.com
2. Mở SQL Editor.
3. Dán toàn bộ nội dung `supabase_schema.sql` và chạy.
4. Vào Project Settings > API, lấy Project URL và `service_role` key.
5. Không chia sẻ hoặc commit service_role key.

## 3. Chạy thử trên máy

```bash
python -m venv .venv
```

Windows:
```bash
.venv\Scripts\activate
```

macOS/Linux:
```bash
source .venv/bin/activate
```

Cài thư viện:
```bash
pip install -r requirements.txt
```

Tạo file `.streamlit/secrets.toml` từ file `.streamlit/secrets.toml.example`, điền thông tin thật.

Chạy:
```bash
streamlit run app.py
```

## 4. Đưa lên GitHub

```bash
git init
git add .
git commit -m "Initial MVP - Tet Cua Chung Ta"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/tet-cua-chung-ta.git
git push -u origin main
```

Kiểm tra `.streamlit/secrets.toml` không bị đưa lên GitHub.

## 5. Deploy Streamlit Community Cloud

1. Truy cập https://share.streamlit.io/
2. Đăng nhập bằng GitHub.
3. Chọn Create app.
4. Chọn repository, branch `main`, main file `app.py`.
5. Mở Advanced settings > Secrets.
6. Dán nội dung secrets thật.
7. Deploy.

## 6. Cấu hình sự kiện

Trong ứng dụng, vào mục Quản trị và nhập `admin_password`.
Có thể bật/tắt sự kiện và thay đổi thời gian mở/đóng. Thời gian nhập được hiểu là giờ Việt Nam.

## 7. Luồng MVP

- Người dùng tạo cây trước ngày khai hội.
- Website cấp đường dẫn công khai và mã quản lý riêng.
- Khách truy cập link cây.
- Khi sự kiện mở, khách gửi lời chúc và chọn vật phẩm.
- Chủ cây có thể duyệt/ẩn lời chúc bằng mã quản lý.

## 8. Lưu ý bảo mật và vận hành

- Service role key chỉ được đặt trong Streamlit Secrets, không đưa vào Git.
- Mã quản lý cây chỉ hiển thị một lần khi tạo cây. Chủ cây cần lưu lại.
- Đây là MVP khởi đầu. Trước khi quảng bá rộng, nên bổ sung CAPTCHA/chống spam, giới hạn tần suất gửi, kiểm duyệt nội dung, logging và kiểm thử tải.
- Với lưu lượng truy cập lớn, cần đánh giá tài nguyên Streamlit Cloud và Supabase.
- Mốc Tết âm lịch được cấu hình trong bảng `events`; kiểm tra và cập nhật lịch âm hằng năm trong trang Quản trị.
