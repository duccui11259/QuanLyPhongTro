import sys
import hashlib
from PyQt5.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
                             QLabel, QPushButton, QTableWidget, QTableWidgetItem, 
                             QHeaderView, QMessageBox, QFrame, QFormLayout, 
                             QLineEdit, QDialog)
from PyQt5.QtCore import Qt, QDate
from PyQt5.QtGui import QFont
from datetime import datetime
from dateutil.relativedelta import relativedelta

########
def hash_password(password):
    return hashlib.sha256(password.encode('utf-8')).hexdigest()
# ==========================================
# GIAO DIỆN HỘP THOẠI ĐỔI MẬT KHẨU
# ==========================================
class DoiMatKhauDialog(QDialog):
    def __init__(self, db_conn, username, parent=None):
        super().__init__(parent)
        self.db_conn = db_conn
        self.username = username
        self.setWindowTitle("Đổi Mật Khẩu")
        self.setFixedSize(350, 200)
        self.setup_ui()

    def setup_ui(self):
        layout = QFormLayout(self)
        
        self.txt_old = QLineEdit()
        self.txt_old.setEchoMode(QLineEdit.Password)
        self.txt_new = QLineEdit()
        self.txt_new.setEchoMode(QLineEdit.Password)
        self.txt_confirm = QLineEdit()
        self.txt_confirm.setEchoMode(QLineEdit.Password)
        
        layout.addRow("Mật khẩu cũ:", self.txt_old)
        layout.addRow("Mật khẩu mới:", self.txt_new)
        layout.addRow("Xác nhận MK mới:", self.txt_confirm)
        
        btn_save = QPushButton("Lưu thay đổi")
        btn_save.setStyleSheet("background-color: #28a745; color: white; font-weight: bold; padding: 7px; border-radius: 4px;")
        btn_save.setCursor(Qt.PointingHandCursor)
        btn_save.clicked.connect(self.luu_mat_khau)
        layout.addRow(btn_save)

    def luu_mat_khau(self):
        old = self.txt_old.text()
        new = self.txt_new.text()
        confirm = self.txt_confirm.text()
        
        if not old or not new or not confirm:
            QMessageBox.warning(self, "Lỗi", "Vui lòng nhập đủ các ô!")
            return
        if new != confirm:
            QMessageBox.warning(self, "Lỗi", "Mật khẩu mới và xác nhận không khớp!")
            return
            
        try:
            # Băm mật khẩu người dùng vừa nhập để xử lý
            old_hashed = hash_password(old)
            new_hashed = hash_password(new)
            
            cursor = self.db_conn.cursor(dictionary=True)
            cursor.execute("SELECT password FROM TaiKhoan WHERE username = %s", (self.username,))
            acc = cursor.fetchone()
            
            # So sánh mật khẩu cũ đã băm với dữ liệu trong database
            if acc and acc['password'] == old_hashed:
                # Lưu mật khẩu MỚI đã băm vào database
                cursor.execute("UPDATE TaiKhoan SET password = %s WHERE username = %s", (new_hashed, self.username))
                self.db_conn.commit()
                QMessageBox.information(self, "Thành công", "Đổi mật khẩu thành công! Hãy nhớ mật khẩu mới nhé.")
                self.accept()
            else:
                QMessageBox.warning(self, "Lỗi", "Mật khẩu cũ không chính xác!")
        except Exception as e:
            QMessageBox.critical(self, "Lỗi", f"Lỗi CSDL: {e}")
class InvoiceDetailDialog(QDialog):
    def __init__(self, invoice, parent=None):
        super().__init__(parent)
        self.invoice = invoice
        self.setWindowTitle(f"Chi tiết hóa đơn tháng {invoice['thang']}/{invoice['nam']}")
        self.setFixedSize(350, 420)
        self.setup_ui()

    def tao_o_nhap_lieu(self, text):
        txt = QLineEdit(str(text))
        txt.setReadOnly(True)
        txt.setStyleSheet("background-color: #f8f9fa; border: 1px solid #ced4da; padding: 4px; color: #333;")
        return txt

    def setup_ui(self):
        layout = QVBoxLayout(self)
        
        lbl_title = QLabel(f"HÓA ĐƠN THÁNG {self.invoice['thang']}/{self.invoice['nam']}")
        lbl_title.setFont(QFont("Arial", 14, QFont.Bold))
        lbl_title.setAlignment(Qt.AlignCenter)
        layout.addWidget(lbl_title)
        layout.addSpacing(10)
        
        form = QFormLayout()
        
        dien_sd = self.invoice.get('dien_moi', 0) - self.invoice.get('dien_cu', 0)
        nuoc_sd = self.invoice.get('nuoc_moi', 0) - self.invoice.get('nuoc_cu', 0)
        
        form.addRow("Tiền phòng:", self.tao_o_nhap_lieu(f"{self.invoice.get('tien_phong', 0):,} ₫"))
        form.addRow(f"Tiền điện ({dien_sd} chữ):", self.tao_o_nhap_lieu(f"{self.invoice.get('tien_dien', 0):,} ₫"))
        form.addRow(f"Tiền nước ({nuoc_sd} khối):", self.tao_o_nhap_lieu(f"{self.invoice.get('tien_nuoc', 0):,} ₫"))
        form.addRow("Phí rác:", self.tao_o_nhap_lieu(f"{self.invoice.get('phi_rac', 0):,} ₫"))
        form.addRow("Phí wifi:", self.tao_o_nhap_lieu(f"{self.invoice.get('phi_wifi', 0):,} ₫"))
        form.addRow("Phí gửi xe:", self.tao_o_nhap_lieu(f"{self.invoice.get('phi_xe', 0):,} ₫"))
        
        layout.addLayout(form)
        layout.addSpacing(10)
        
        # Tổng tiền
        tong_layout = QHBoxLayout()
        lbl_tong = QLabel("TỔNG CỘNG:")
        lbl_tong.setFont(QFont("Arial", 12, QFont.Bold))
        txt_tong = self.tao_o_nhap_lieu(f"{self.invoice.get('tong_tien', 0):,} ₫")
        txt_tong.setFont(QFont("Arial", 12, QFont.Bold))
        txt_tong.setStyleSheet("background-color: #fff; border: 2px solid #28a745; padding: 5px; color: #28a745;")
        
        tong_layout.addWidget(lbl_tong)
        tong_layout.addWidget(txt_tong)
        layout.addLayout(tong_layout)
        
        btn_close = QPushButton("Đóng")
        btn_close.setStyleSheet("background-color: #6c757d; color: white; padding: 8px; border-radius: 4px; font-weight: bold;")
        btn_close.clicked.connect(self.accept)
        layout.addWidget(btn_close)
# ==========================================
# GIAO DIỆN CHÍNH CỦA KHÁCH THUÊ
# ==========================================
class UserWindow(QMainWindow):
    def __init__(self, db_conn, cccd, logout_callback=None):
        super().__init__()
        self.db_conn = db_conn
        self.cccd = cccd
        self.logout_callback = logout_callback
        
        self.setWindowTitle("Phần Mềm Quản Lý Phòng Trọ - Khách Thuê")
        self.resize(1100, 700)
        
        self.user_data = {}
        self.room_data = {}
        self.current_invoice = {}
        self.history_invoices = []
        self.roommate_names = "Không có"
        
        self.load_data_from_db()
        self.setup_ui()

    def load_data_from_db(self):
        try:
            cursor = self.db_conn.cursor(dictionary=True)
            
            # 1. Lấy thông tin khách
            cursor.execute("SELECT ho_ten, ma_phong FROM KhachThue WHERE cccd = %s", (self.cccd,))
            self.user_data = cursor.fetchone() or {'ho_ten': 'Khách', 'ma_phong': ''}
            ma_phong = self.user_data['ma_phong']
            
            if ma_phong:
                # 2. Lấy danh sách NGƯỜI Ở CÙNG (trừ bản thân ra)
                cursor.execute("SELECT ho_ten FROM KhachThue WHERE ma_phong = %s AND cccd != %s", (ma_phong, self.cccd))
                roommates = cursor.fetchall()
                if roommates:
                    self.roommate_names = ", ".join([r['ho_ten'] for r in roommates])

                # 3. Lấy thông tin phòng
                cursor.execute("SELECT * FROM Phong WHERE ma_phong = %s", (ma_phong,))
                self.room_data = cursor.fetchone() or {}
                
                # 4. Lấy chỉ số điện nước mới nhất
                cursor.execute("SELECT dien_moi, nuoc_moi FROM HoaDon WHERE ma_phong = %s ORDER BY id DESC LIMIT 1", (ma_phong,))
                dien_nuoc = cursor.fetchone()
                if dien_nuoc:
                    self.room_data['dien_hien_tai'] = dien_nuoc['dien_moi']
                    self.room_data['nuoc_hien_tai'] = dien_nuoc['nuoc_moi']
                else:
                    self.room_data['dien_hien_tai'] = 0
                    self.room_data['nuoc_hien_tai'] = 0

                # 5. Lấy Hóa đơn KÌ NÀY (Chưa thu)
                cursor.execute("SELECT * FROM HoaDon WHERE ma_phong = %s AND trang_thai = 'Chưa thu' ORDER BY id DESC LIMIT 1", (ma_phong,))
                self.current_invoice = cursor.fetchone() or {}

                # 6. Lấy LỊCH SỬ hóa đơn (Đã thu)
                cursor.execute("SELECT * FROM HoaDon WHERE ma_phong = %s AND trang_thai = 'Đã thu' ORDER BY nam DESC, thang DESC", (ma_phong,))
                self.history_invoices = cursor.fetchall()

        except Exception as e:
            print("Lỗi tải dữ liệu User:", e)

    def tao_o_nhap_lieu(self, text, is_highlight=False):
        txt = QLineEdit(str(text))
        txt.setReadOnly(True)
        if is_highlight:
            txt.setStyleSheet("background-color: #ffe6e6; border: 1px solid #ff4d4d; padding: 4px; color: red; font-weight: bold;")
        else:
            txt.setStyleSheet("background-color: #f8f9fa; border: 1px solid #ced4da; padding: 4px; color: #333;")
        return txt

    def setup_ui(self):
        main_widget = QWidget()
        self.setCentralWidget(main_widget)
        
        main_layout = QHBoxLayout(main_widget)
        main_layout.setContentsMargins(10, 10, 10, 10)
        main_layout.setSpacing(15)
        
        # ==========================================
        # CỘT TRÁI: SIDEBAR THÔNG TIN
        # ==========================================
        sidebar = QFrame()
        sidebar.setObjectName("sidebarFrame")
        sidebar.setFixedWidth(290)
        sidebar.setStyleSheet("#sidebarFrame { background-color: #ffffff; border-right: 2px solid #dee2e6; }")
        sidebar_layout = QVBoxLayout(sidebar)
        sidebar_layout.setAlignment(Qt.AlignTop)
        
        lbl_title = QLabel("Quản Lý Phòng Trọ")
        lbl_title.setFont(QFont("Arial", 14, QFont.Bold))
        lbl_title.setAlignment(Qt.AlignCenter)
        
        lbl_hello = QLabel(f"Xin Chào!\n{self.user_data.get('ho_ten', '')}")
        lbl_hello.setFont(QFont("Arial", 12, QFont.Bold))
        lbl_hello.setStyleSheet("color: #0056b3;")
        lbl_hello.setAlignment(Qt.AlignCenter)
        
        sidebar_layout.addWidget(lbl_title)
        sidebar_layout.addWidget(lbl_hello)
        sidebar_layout.addSpacing(15)

        # Form Thông tin phòng
        lbl_info_phong = QLabel("Thông Tin Phòng Trọ")
        lbl_info_phong.setFont(QFont("Arial", 12, QFont.Bold))
        lbl_info_phong.setAlignment(Qt.AlignCenter)
        sidebar_layout.addWidget(lbl_info_phong)

        form_phong = QFormLayout()
        form_phong.setVerticalSpacing(10)
        lbl_roommates = QLabel(self.roommate_names)
        lbl_roommates.setWordWrap(True)
        lbl_roommates.setStyleSheet("background-color: #f8f9fa; border: 1px solid #ced4da; padding: 4px; color: #333;")

        form_phong.addRow("Mã Phòng:", self.tao_o_nhap_lieu(self.room_data.get('ma_phong', '')))
        form_phong.addRow("Người Cùng Lập:", lbl_roommates)
        form_phong.addRow("Số Người Ở:", self.tao_o_nhap_lieu(self.room_data.get('so_nguoi_hien_tai', 0)))
        form_phong.addRow("Chữ Điện:", self.tao_o_nhap_lieu(f"{self.room_data.get('dien_hien_tai', 0)} chữ"))
        form_phong.addRow("Chữ Nước:", self.tao_o_nhap_lieu(f"{self.room_data.get('nuoc_hien_tai', 0)} khối"))
        form_phong.addRow("Tiền Cọc:", self.tao_o_nhap_lieu(f"{self.room_data.get('tien_coc', 0):,} ₫"))
        form_phong.addRow("Giá Thuê:", self.tao_o_nhap_lieu(f"{self.room_data.get('gia_thue', 0):,} ₫"))
        sidebar_layout.addLayout(form_phong)
        sidebar_layout.addSpacing(15)

        # Form Hợp đồng
        lbl_hop_dong = QLabel("Hợp Đồng Thuê Trọ")
        lbl_hop_dong.setFont(QFont("Arial", 12, QFont.Bold))
        lbl_hop_dong.setAlignment(Qt.AlignCenter)
        sidebar_layout.addWidget(lbl_hop_dong)

        form_hd = QFormLayout()
        form_hd.setVerticalSpacing(10)
        
        ngay_lap = self.room_data.get('ngay_bat_dau_thue')
        thoi_han = self.room_data.get('thoi_han_hop_dong', 0)
        ngay_lap_str = ngay_lap.strftime('%d/%m/%Y') if ngay_lap else "Chưa ký"
        
        con_lai = 0
        if ngay_lap and thoi_han:
            ngay_het_han = ngay_lap + relativedelta(months=thoi_han)
            con_lai = (ngay_het_han.year - datetime.now().year) * 12 + (ngay_het_han.month - datetime.now().month)
            if con_lai < 0: con_lai = 0
            
        form_hd.addRow("Ngày Lập HĐ:", self.tao_o_nhap_lieu(ngay_lap_str))
        form_hd.addRow("Thời Hạn HĐ:", self.tao_o_nhap_lieu(f"{thoi_han} tháng"))
        form_hd.addRow("Còn Lại:", self.tao_o_nhap_lieu(f"{con_lai} tháng"))
        sidebar_layout.addLayout(form_hd)

        main_layout.addWidget(sidebar)

        # ==========================================
        # CỘT PHẢI: KHU VỰC HÓA ĐƠN TRỰC TIẾP (ĐÃ BỎ TAB)
        # ==========================================
        right_container = QWidget()
        right_layout = QVBoxLayout(right_container)
        right_layout.setContentsMargins(10, 0, 10, 0)
        
        # --- Phần 1: Hóa Đơn Kỳ Này ---
        lbl_hd_title = QLabel("Hóa Đơn Kỳ Này")
        lbl_hd_title.setFont(QFont("Arial", 16, QFont.Bold))
        lbl_hd_title.setAlignment(Qt.AlignCenter)
        right_layout.addWidget(lbl_hd_title)
        right_layout.addSpacing(10)
        
        top_split = QHBoxLayout()
        
        # Trái: Chi tiết Điện nước
        form_chi_tiet = QFormLayout()
        dien_sd = (self.current_invoice.get('dien_moi', 0) - self.current_invoice.get('dien_cu', 0)) if self.current_invoice else 0
        nuoc_sd = (self.current_invoice.get('nuoc_moi', 0) - self.current_invoice.get('nuoc_cu', 0)) if self.current_invoice else 0
        tien_dien = self.current_invoice.get('tien_dien', 0)
        tien_nuoc = self.current_invoice.get('tien_nuoc', 0)
        tien_phong = self.current_invoice.get('tien_phong', self.room_data.get('gia_thue', 0))
        
        # Xử lý hạn thanh toán
        han_tt = self.current_invoice.get('han_thanh_toan') if self.current_invoice else None
        han_str = han_tt.strftime('%d/%m/%Y') if han_tt else "Chưa có"
        
        form_chi_tiet.addRow("Hạn thanh toán:", self.tao_o_nhap_lieu(han_str, is_highlight=True)) # HIỆN HẠN THANH TOÁN ĐỎ DÀY
        form_chi_tiet.addRow("Giá phòng:", self.tao_o_nhap_lieu(f"{tien_phong:,} ₫"))
        form_chi_tiet.addRow("Chữ điện sử dụng:", self.tao_o_nhap_lieu(f"{dien_sd} chữ"))
        form_chi_tiet.addRow("Tổng tiền điện:", self.tao_o_nhap_lieu(f"{tien_dien:,} ₫"))
        form_chi_tiet.addRow("Chữ nước sử dụng:", self.tao_o_nhap_lieu(f"{nuoc_sd} khối"))
        form_chi_tiet.addRow("Tổng tiền nước:", self.tao_o_nhap_lieu(f"{tien_nuoc:,} ₫"))
        
        top_split.addLayout(form_chi_tiet)
        
        # Phải: Bảng phụ phí
        phi_layout = QVBoxLayout()
        lbl_phi = QLabel("Bảng chi phí phụ:")
        lbl_phi.setFont(QFont("Arial", 11, QFont.Bold))
        phi_layout.addWidget(lbl_phi)
        
        table_phi = QTableWidget()
        table_phi.setColumnCount(2)
        table_phi.setHorizontalHeaderLabels(["Tên chi phí", "Số tiền"])
        table_phi.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        table_phi.setRowCount(3)
        p_rac = self.current_invoice.get('phi_rac', 0) if self.current_invoice else 0
        p_wifi = self.current_invoice.get('phi_wifi', 0) if self.current_invoice else 0
        p_xe = self.current_invoice.get('phi_xe', 0) if self.current_invoice else 0

        phu_phi = [
            ("Phí rác", f"{p_rac:,} ₫"),
            ("Wifi", f"{p_wifi:,} ₫"),
            ("Gửi xe", f"{p_xe:,} ₫")
        ]
        
        for i, (ten, tien) in enumerate(phu_phi):
            table_phi.setItem(i, 0, QTableWidgetItem(ten))
            table_phi.setItem(i, 1, QTableWidgetItem(tien))
            
        phi_layout.addWidget(table_phi)
        
        top_split.addLayout(phi_layout)
        right_layout.addLayout(top_split)
        
        # TỔNG TIÊN
        tong_tien = self.current_invoice.get('tong_tien', 0)
        tong_layout = QHBoxLayout()
        lbl_tong_title = QLabel("Tổng thanh toán:")
        lbl_tong_title.setFont(QFont("Arial", 14, QFont.Bold))
        txt_tong = self.tao_o_nhap_lieu(f"{tong_tien:,} ₫")
        txt_tong.setFont(QFont("Arial", 14, QFont.Bold))
        txt_tong.setStyleSheet("background-color: #fff; border: 2px solid #dc3545; padding: 5px; color: #dc3545;")
        tong_layout.addWidget(lbl_tong_title)
        tong_layout.addWidget(txt_tong)
        tong_layout.addStretch()
        right_layout.addLayout(tong_layout)
        right_layout.addSpacing(20)
        # --- NÚT BẤM THANH TOÁN ---
        self.btn_pay = QPushButton()
        self.btn_pay.setFixedHeight(40)
        
        if not self.current_invoice:
            # Trường hợp 1: Không có hóa đơn nào chưa thanh toán
            self.btn_pay.setEnabled(False)
            self.btn_pay.setText("✅ Hóa đơn đã được thanh toán")
            self.btn_pay.setStyleSheet("background-color: #e9ecef; color: #28a745; border-radius: 5px; font-weight: bold;")
        elif self.current_invoice.get('khach_da_bam_pay') == 1:
            # Trường hợp 2: Có hóa đơn nhưng đang chờ Admin duyệt
            self.btn_pay.setEnabled(False)
            self.btn_pay.setText("⏳ Đang chờ Admin xác nhận tiền...")
            self.btn_pay.setStyleSheet("background-color: #fff3cd; color: #856404; border-radius: 5px; font-weight: bold;")
        else:
            # Trường hợp 3: Có hóa đơn mới và khách chưa bấm xác nhận
            self.btn_pay.setText("💳 Xác nhận đã chuyển khoản")
            self.btn_pay.setStyleSheet("background-color: #28a745; color: white; font-weight: bold; font-size: 14px; border-radius: 5px; padding: 10px;")
            self.btn_pay.setCursor(Qt.PointingHandCursor)
            self.btn_pay.clicked.connect(self.gui_yeu_cau_thanh_toan)
        
        right_layout.addWidget(self.btn_pay)
        # --- Phần 2: Lịch Sử Hóa Đơn ---
        lbl_history = QLabel("Lịch sử thanh toán")
        lbl_history.setFont(QFont("Arial", 14, QFont.Bold))
        right_layout.addWidget(lbl_history)
        
        self.table_history = QTableWidget()
        self.table_history.setColumnCount(3)
        self.table_history.setHorizontalHeaderLabels(["Kỳ Hóa Đơn", "Tổng tiền", "Thao tác"])
        self.table_history.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        
        self.table_history.setRowCount(len(self.history_invoices))
        for row, hd in enumerate(self.history_invoices):
            ky_tt = f"Tháng {hd['thang']}/{hd['nam']}"
            self.table_history.setItem(row, 0, QTableWidgetItem(ky_tt))
            self.table_history.setItem(row, 1, QTableWidgetItem(f"{hd['tong_tien']:,} ₫"))
            
            btn_xem = QPushButton("Xem chi tiết")
            btn_xem.setStyleSheet("color: #007bff; border: none; text-decoration: underline; background: transparent;")
            btn_xem.setCursor(Qt.PointingHandCursor)
            btn_xem.clicked.connect(lambda checked, inv=hd: self.xem_chi_tiet_hd(inv))
            self.table_history.setCellWidget(row, 2, btn_xem)
            
        right_layout.addWidget(self.table_history)

        # --- NÚT ĐỔI MẬT KHẨU VÀ ĐĂNG XUẤT ---
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        
        btn_change_pass = QPushButton("🔑 Đổi mật khẩu")
        btn_change_pass.setStyleSheet("background-color: #17a2b8; color: white; font-weight: bold; padding: 8px 15px; border-radius: 4px;")
        btn_change_pass.setCursor(Qt.PointingHandCursor)
        btn_change_pass.clicked.connect(self.mo_dialog_doi_mat_khau)
        btn_layout.addWidget(btn_change_pass)
        
        btn_logout = QPushButton("🚪 Đăng xuất")
        btn_logout.setStyleSheet("background-color: #6c757d; color: white; font-weight: bold; padding: 8px 15px; border-radius: 4px;")
        btn_logout.setCursor(Qt.PointingHandCursor)
        btn_logout.clicked.connect(self.logout)
        btn_layout.addWidget(btn_logout)
        
        right_layout.addLayout(btn_layout)
        main_layout.addWidget(right_container)
    def gui_yeu_cau_thanh_toan(self):
        if not self.current_invoice:
            return
            
        reply = QMessageBox.question(self, "Xác nhận", 
                                   "Bạn xác nhận đã chuyển khoản đủ số tiền cho chủ nhà?",
                                   QMessageBox.Yes | QMessageBox.No)
        
        if reply == QMessageBox.Yes:
            try:
                cursor = self.db_conn.cursor()
                sql = "UPDATE HoaDon SET khach_da_bam_pay = 1 WHERE id = %s"
                cursor.execute(sql, (self.current_invoice['id'],))
                self.db_conn.commit()
                
                QMessageBox.information(self, "Thành công", "Đã gửi thông báo. Vui lòng chờ Admin kiểm tra và xác nhận hóa đơn!")
                
                # Cập nhật lại giao diện nút
                self.btn_pay.setEnabled(False)
                self.btn_pay.setText("✅ Đang chờ Admin xác nhận...")
                self.btn_pay.setStyleSheet("background-color: #e9ecef; color: #6c757d;")
                
            except Exception as e:
                QMessageBox.critical(self, "Lỗi", f"Không thể gửi yêu cầu: {e}")
    def xem_chi_tiet_hd(self, invoice):
        dialog = InvoiceDetailDialog(invoice, self)
        dialog.exec_()
    def mo_dialog_doi_mat_khau(self):
        dialog = DoiMatKhauDialog(self.db_conn, self.cccd, self)
        dialog.exec_()

    def logout(self):
        self.close()
        if self.logout_callback:
            self.logout_callback()