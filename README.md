### tạo môi trường ảo
python -m venv .venv
### kích hoạt môi trường ảo
.venv\Scripts\activate.bat

### cài đặt các thư viện

pip install -r requirements.txt

### Thiết lập Cơ sở dữ liệu

1. Mở MySQL dùng phpMyadmin của xampp hoặc laragon
2. Import database quanlynhatro.sql

### Chạy Ứng Dụng

python main.py

* tài khoản admin mặc định:
- tên đăng nhập: admin
- mật khẩu: admin123
* tài khoản người dùng được tạo tự động khi admin thêm khách
- tên đăng nhập là cccd
- mật khẩu mặc định là: 123456