import sys
import mysql.connector
import hashlib
from PyQt5.QtWidgets import (QApplication, QWidget, QVBoxLayout, QLabel, 
                             QLineEdit, QPushButton, QMessageBox)
from PyQt5.QtCore import Qt
from admin import AdminWindow
from user import UserWindow

def hash_password(password):
    return hashlib.sha256(password.encode('utf-8')).hexdigest()

class LoginWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Đăng nhập hệ thống")
        self.setFixedSize(350, 250)
        
        try:
            self.db_conn = mysql.connector.connect(
                host="localhost", user="root", password="", database="QuanLyNhaTro"
            )
        except Exception as e:
            QMessageBox.critical(self, "Lỗi kết nối", f"Không thể kết nối CSDL: {e}")
            sys.exit()

        self.setup_ui()

    def setup_ui(self):
        layout = QVBoxLayout()
        layout.setAlignment(Qt.AlignCenter)

        title = QLabel("QUẢN LÝ NHÀ TRỌ")
        title.setStyleSheet("font-size: 18px; font-weight: bold; margin-bottom: 20px;")
        title.setAlignment(Qt.AlignCenter)
        layout.addWidget(title)

        self.txt_username = QLineEdit()
        self.txt_username.setPlaceholderText("Tài khoản (VD: admin hoặc khach_a100)")
        layout.addWidget(self.txt_username)

        self.txt_password = QLineEdit()
        self.txt_password.setPlaceholderText("Mật khẩu")
        self.txt_password.setEchoMode(QLineEdit.Password)
        layout.addWidget(self.txt_password)

        btn_login = QPushButton("Đăng nhập")
        btn_login.setStyleSheet("background-color: #0059b3; color: white; padding: 8px;")
        btn_login.clicked.connect(self.handle_login)
        layout.addWidget(btn_login)

        self.setLayout(layout)

    def handle_login(self):
        user = self.txt_username.text()
        pwd = self.txt_password.text()

        if not user or not pwd:
            QMessageBox.warning(self, "Lỗi", "Vui lòng nhập đủ tài khoản và mật khẩu!")
            return

        cursor = self.db_conn.cursor(dictionary=True)
        hashed_pwd = hash_password(pwd) # Mã hóa mật khẩu người dùng vừa nhập
        cursor.execute("SELECT * FROM TaiKhoan WHERE username = %s AND password = %s", (user, hashed_pwd))
        account = cursor.fetchone()

        if account:
            role = account['role']
            
            # Thay vì đóng hẳn Login (self.close), ta chỉ ẩn nó đi (self.hide)
            # và truyền hàm self.show_login sang cửa sổ mới
            if role == 'admin':
                self.app_window = AdminWindow(self.db_conn, logout_callback=self.show_login)
            else:
                self.app_window = UserWindow(self.db_conn, user, logout_callback=self.show_login)
            
            self.app_window.show()
            self.hide() # Ẩn cửa sổ đăng nhập
        else:
            QMessageBox.critical(self, "Thất bại", "Tài khoản hoặc mật khẩu không chính xác!")

    # Hàm này sẽ được gọi khi nhấn nút Đăng xuất ở Admin/User
    def show_login(self):
        self.txt_username.clear() # Xóa chữ ở ô tài khoản cũ
        self.txt_password.clear() # Xóa chữ ở ô mật khẩu cũ
        self.show()               # Hiển thị lại cửa sổ đăng nhập

if __name__ == '__main__':
    app = QApplication(sys.argv)
    login_screen = LoginWindow()
    login_screen.show()
    sys.exit(app.exec_())