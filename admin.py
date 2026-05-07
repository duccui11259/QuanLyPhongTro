import sys
import hashlib
from PyQt5.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
                             QLabel, QPushButton, QStackedWidget, QFrame, 
                             QGridLayout, QScrollArea, QMessageBox, QDialog, 
                             QFormLayout, QLineEdit, QSpinBox, QTableWidget, QApplication,
                             QTableWidgetItem, QHeaderView, QCheckBox, QComboBox, QDateEdit)
from PyQt5.QtCore import Qt, QDate
from PyQt5.QtGui import QFont
from PyQt5.QtChart import QChart, QChartView, QPieSeries, QPieSlice
from PyQt5.QtGui import QPainter
from datetime import datetime
#########
def hash_password(password):
    return hashlib.sha256(password.encode('utf-8')).hexdigest()
# ==========================================
# CỬA SỔ THÊM PHÒNG
# ==========================================
class AddRoomDialog(QDialog):
    def __init__(self, db_conn, parent=None):
        super().__init__(parent)
        self.db_conn = db_conn
        self.setWindowTitle("Thêm Phòng Mới")
        self.setFixedSize(350, 200)

        layout = QFormLayout(self)
        self.txt_ma_phong = QLineEdit()
        self.txt_ma_phong.setPlaceholderText("VD: A103")
        
        self.spin_gia = QSpinBox()
        self.spin_gia.setMaximum(100000000)
        self.spin_gia.setSingleStep(100000)
        self.spin_gia.setValue(1500000)

        self.spin_max_nguoi = QSpinBox()
        self.spin_max_nguoi.setMinimum(1)
        self.spin_max_nguoi.setMaximum(10)
        self.spin_max_nguoi.setValue(4)

        layout.addRow("Mã phòng:", self.txt_ma_phong)
        layout.addRow("Giá thuê (VNĐ):", self.spin_gia)
        layout.addRow("Số người tối đa:", self.spin_max_nguoi)

        btn_layout = QHBoxLayout()
        btn_save = QPushButton("Lưu")
        btn_save.setStyleSheet("background-color: #28a745; color: white; padding: 5px;")
        btn_save.clicked.connect(self.save_data)
        
        btn_cancel = QPushButton("Hủy")
        btn_cancel.clicked.connect(self.reject)
        
        btn_layout.addWidget(btn_save)
        btn_layout.addWidget(btn_cancel)
        layout.addRow(btn_layout)

    def save_data(self):
        ma = self.txt_ma_phong.text().strip()
        gia = self.spin_gia.value()
        max_nguoi = self.spin_max_nguoi.value()

        if not ma:
            QMessageBox.warning(self, "Lỗi", "Vui lòng nhập mã phòng!")
            return

        try:
            cursor = self.db_conn.cursor()
            cursor.execute("INSERT INTO Phong (ma_phong, gia_thue, so_nguoi_toi_da, trang_thai) VALUES (%s, %s, %s, 'Trống')", (ma, gia, max_nguoi))
            self.db_conn.commit()
            QMessageBox.information(self, "Thành công", "Đã thêm phòng mới!")
            self.accept()
        except Exception as e:
            QMessageBox.critical(self, "Lỗi Database", f"Có lỗi xảy ra (có thể trùng mã phòng):\n{e}")

# ==========================================
# CỬA SỔ QUẢN LÝ KHÁCH THUÊ VÀ HỢP ĐỒNG
# ==========================================
class TenantManagementDialog(QDialog):
    def __init__(self, db_conn, room_data, parent=None):
        super().__init__(parent)
        self.db_conn = db_conn
        self.room_data = room_data
        self.setWindowTitle(f"Quản lý phòng {room_data['ma_phong']}")
        self.setFixedSize(500, 700) 

        layout = QVBoxLayout(self)

        # --- PHẦN 1: FORM THÊM KHÁCH MỚI & HỢP ĐỒNG ---
        layout.addWidget(QLabel("<b>THÊM KHÁCH VÀ TẠO TÀI KHOẢN</b>"))
        form_layout = QFormLayout()
        
        self.txt_ten = QLineEdit()
        self.txt_ten.setPlaceholderText("Nhập họ và tên")
        
        self.txt_cccd = QLineEdit()
        self.txt_cccd.setPlaceholderText("Nhập đúng 12 số CCCD")
        
        self.chk_dai_dien = QCheckBox("Là người đại diện (Đứng tên Hợp đồng)")
        
        # Ô nhập Tiền Cọc & Thời hạn hợp đồng
        self.lbl_coc = QLabel("Tiền cọc (VNĐ):")
        self.txt_tien_coc = QLineEdit()
        self.txt_tien_coc.setPlaceholderText("VD: 1000000")
        
        self.lbl_hop_dong = QLabel("Hợp đồng (Tháng):")
        self.spin_hop_dong = QSpinBox()
        self.spin_hop_dong.setRange(1, 60)
        self.spin_hop_dong.setValue(12) 
        
        form_layout.addRow("Họ tên:", self.txt_ten)
        form_layout.addRow("Số CCCD:", self.txt_cccd)
        form_layout.addRow("", self.chk_dai_dien)
        form_layout.addRow(self.lbl_coc, self.txt_tien_coc)
        form_layout.addRow(self.lbl_hop_dong, self.spin_hop_dong)
        
        # Ẩn hiện phần hợp đồng nếu phòng đã có người
        if self.room_data['so_nguoi_hien_tai'] == 0:
            self.chk_dai_dien.setChecked(True)
            self.chk_dai_dien.setEnabled(False) # Bắt buộc là đại diện nếu phòng trống
        else:
            self.lbl_coc.hide()
            self.txt_tien_coc.hide()
            self.lbl_hop_dong.hide()
            self.spin_hop_dong.hide()
            self.chk_dai_dien.hide()
        
        btn_them = QPushButton("Thêm khách & Cấp tài khoản")
        btn_them.setStyleSheet("background-color: #28a745; color: white; padding: 8px; font-weight: bold;")
        btn_them.clicked.connect(self.add_tenant)
        form_layout.addRow(btn_them)
        
        layout.addLayout(form_layout)
        layout.addSpacing(10)
        
        # --- PHẦN 2: DANH SÁCH KHÁCH ĐANG Ở ---
        layout.addWidget(QLabel("<b>DANH SÁCH THÀNH VIÊN ĐANG Ở</b>"))
        self.table = QTableWidget()
        self.table.setColumnCount(3)
        self.table.setHorizontalHeaderLabels(["Họ tên", "Số CCCD", "Vai trò"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.setSelectionBehavior(QTableWidget.SelectRows) 
        self.table.setSelectionMode(QTableWidget.SingleSelection)
        layout.addWidget(self.table)
        
        btn_xoa = QPushButton("Xóa thành viên đang chọn")
        btn_xoa.setStyleSheet("background-color: #dc3545; color: white; padding: 5px; border-radius: 4px; font-weight: bold;")
        btn_xoa.clicked.connect(self.delete_tenant)
        layout.addWidget(btn_xoa)

        self.load_tenants()
        layout.addSpacing(10)

        # --- PHẦN 3: CÁC NÚT ĐỔI TRẠNG THÁI PHÒNG ---
        layout.addWidget(QLabel("<b>CẬP NHẬT TRẠNG THÁI PHÒNG</b>"))
        status_layout = QHBoxLayout()
        
        btn_trong = QPushButton("Đang trống")
        btn_trong.setStyleSheet("background-color: #f8f9fa; color: black; border: 1px solid #ccc; padding: 8px; border-radius: 4px; font-weight: bold;")
        btn_trong.clicked.connect(lambda: self.change_status("Trống"))
        
        btn_cho_thue = QPushButton("Đang cho thuê")
        btn_cho_thue.setStyleSheet("background-color: #17a2b8; color: white; padding: 8px; border-radius: 4px; font-weight: bold;")
        btn_cho_thue.clicked.connect(lambda: self.change_status("Đang cho thuê"))
        
        btn_sua_chua = QPushButton("Đang sửa chữa")
        btn_sua_chua.setStyleSheet("background-color: #ffc107; color: black; padding: 8px; border-radius: 4px; font-weight: bold;")
        btn_sua_chua.clicked.connect(lambda: self.change_status("Đang sửa chữa"))
        
        status_layout.addWidget(btn_trong)
        status_layout.addWidget(btn_cho_thue)
        status_layout.addWidget(btn_sua_chua)
        
        layout.addLayout(status_layout)

    def load_tenants(self):
        cursor = self.db_conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM KhachThue WHERE ma_phong = %s", (self.room_data['ma_phong'],))
        tenants = cursor.fetchall()
        
        self.table.setRowCount(len(tenants))
        for row, t in enumerate(tenants):
            self.table.setItem(row, 0, QTableWidgetItem(t['ho_ten']))
            self.table.setItem(row, 1, QTableWidgetItem(t['cccd']))
            vai_tro = "Đại diện" if t['la_dai_dien'] else "Thành viên"
            self.table.setItem(row, 2, QTableWidgetItem(vai_tro))

    def add_tenant(self):
        ten = self.txt_ten.text().strip()
        cccd = self.txt_cccd.text().strip()
        is_rep = 1 if self.chk_dai_dien.isChecked() else 0

        if not ten or not cccd:
            QMessageBox.warning(self, "Lỗi", "Vui lòng nhập đủ Họ tên và CCCD!")
            return
            
        if len(cccd) != 12 or not cccd.isdigit():
            QMessageBox.warning(self, "Lỗi định dạng", "Số CCCD không hợp lệ! Vui lòng nhập đúng 12 chữ số.")
            return
            
        if self.room_data['so_nguoi_hien_tai'] >= self.room_data['so_nguoi_toi_da']:
            QMessageBox.warning(self, "Lỗi", "Phòng này đã đạt số người ở tối đa!")
            return

        try:
            cursor = self.db_conn.cursor()
            
            # Xử lý Hợp đồng nếu là người đầu tiên
            if is_rep:
                tien_coc_str = self.txt_tien_coc.text().strip().replace(',', '').replace('.', '')
                if not tien_coc_str.isdigit():
                    QMessageBox.warning(self, "Lỗi", "Vui lòng nhập đúng số tiền cọc (Chỉ nhập số)!")
                    return
                
                tien_coc = int(tien_coc_str)
                thoi_han = self.spin_hop_dong.value()
                ngay_thue = datetime.now().strftime('%Y-%m-%d')
                
                cursor.execute("""
                    UPDATE Phong SET so_nguoi_hien_tai = so_nguoi_hien_tai + 1, nguoi_dai_dien = %s, 
                    trang_thai = 'Đang cho thuê', tien_coc = %s, thoi_han_hop_dong = %s, ngay_bat_dau_thue = %s 
                    WHERE ma_phong = %s
                """, (ten, tien_coc, thoi_han, ngay_thue, self.room_data['ma_phong']))
                msg_success = f"Đã lập hợp đồng cho {ten}!\n- Cọc: {tien_coc:,}đ\n- Hợp đồng: {thoi_han} tháng."
            else:
                cursor.execute("UPDATE Phong SET so_nguoi_hien_tai = so_nguoi_hien_tai + 1 WHERE ma_phong = %s", (self.room_data['ma_phong'],))
                msg_success = f"Đã thêm thành viên {ten} vào phòng!"

            hashed_default_pwd = hash_password('123456') # Băm mật khẩu mặc định
            cursor.execute("INSERT INTO TaiKhoan (username, password, role, ma_phong) VALUES (%s, %s, 'user', %s)", (cccd, hashed_default_pwd, self.room_data['ma_phong']))
            cursor.execute("INSERT INTO KhachThue (cccd, ho_ten, ma_phong, la_dai_dien) VALUES (%s, %s, %s, %s)", (cccd, ten, self.room_data['ma_phong'], is_rep))
            
            self.db_conn.commit()
            QMessageBox.information(self, "Thành công", f"{msg_success}\n\nTài khoản đăng nhập:\n- User: {cccd}\n- Pass: 123456")
            self.accept()
            
        except Exception as e:
            self.db_conn.rollback()
            QMessageBox.critical(self, "Lỗi", f"Không thể thêm khách:\n{e}")

    def delete_tenant(self):
        selected_rows = self.table.selectionModel().selectedRows()
        if not selected_rows:
            QMessageBox.warning(self, "Chú ý", "Vui lòng chọn một thành viên trong bảng để xóa!")
            return
            
        row = selected_rows[0].row()
        ho_ten = self.table.item(row, 0).text()
        cccd = self.table.item(row, 1).text()
        vai_tro = self.table.item(row, 2).text()
        
        reply = QMessageBox.question(self, 'Xác nhận xóa', 
                                     f'Bạn có chắc chắn muốn xóa khách "{ho_ten}"?\nTài khoản của khách cũng sẽ bị thu hồi.', 
                                     QMessageBox.Yes | QMessageBox.No)
        if reply == QMessageBox.No: return
        
        try:
            cursor = self.db_conn.cursor()
            cursor.execute("DELETE FROM KhachThue WHERE cccd = %s", (cccd,))
            cursor.execute("DELETE FROM TaiKhoan WHERE username = %s", (cccd,))
            
            if vai_tro == "Đại diện":
                cursor.execute("UPDATE Phong SET so_nguoi_hien_tai = so_nguoi_hien_tai - 1, nguoi_dai_dien = NULL WHERE ma_phong = %s", (self.room_data['ma_phong'],))
            else:
                cursor.execute("UPDATE Phong SET so_nguoi_hien_tai = so_nguoi_hien_tai - 1 WHERE ma_phong = %s", (self.room_data['ma_phong'],))
            
            # Kiểm tra xem phòng có còn người không
            cursor.execute("SELECT so_nguoi_hien_tai FROM Phong WHERE ma_phong = %s", (self.room_data['ma_phong'],))
            so_nguoi_con_lai = cursor.fetchone()[0]
            if so_nguoi_con_lai == 0:
                cursor.execute("UPDATE Phong SET trang_thai = 'Trống' WHERE ma_phong = %s", (self.room_data['ma_phong'],))
                
            self.db_conn.commit()
            QMessageBox.information(self, "Thành công", f"Đã xóa thành viên {ho_ten}!")
            self.room_data['so_nguoi_hien_tai'] -= 1
            self.load_tenants()
            
        except Exception as e:
            self.db_conn.rollback()
            QMessageBox.critical(self, "Lỗi", f"Không thể xóa thành viên:\n{e}")

    def change_status(self, new_status):
        try:
            cursor = self.db_conn.cursor()
            if new_status == "Đang sửa chữa" and self.room_data['so_nguoi_hien_tai'] > 0:
                QMessageBox.warning(self, "Lỗi", "Không thể Sửa chữa vì phòng đang có người ở!")
                return
            if new_status == "Đang cho thuê" and self.room_data['so_nguoi_hien_tai'] == 0:
                QMessageBox.warning(self, "Lỗi", "Không thể chuyển sang 'Đang cho thuê' vì phòng chưa có khách!")
                return
                
            if new_status == "Trống":
                if self.room_data['so_nguoi_hien_tai'] > 0:
                    reply = QMessageBox.question(self, 'Xác nhận trả phòng', 'Bạn đang chuyển phòng sang "Trống". Sẽ XÓA TOÀN BỘ danh sách khách. Chắc chắn không?', QMessageBox.Yes | QMessageBox.No)
                    if reply == QMessageBox.No: return
                cursor.execute("DELETE FROM TaiKhoan WHERE ma_phong = %s", (self.room_data['ma_phong'],))
                cursor.execute("DELETE FROM KhachThue WHERE ma_phong = %s", (self.room_data['ma_phong'],))
                cursor.execute("UPDATE Phong SET trang_thai = %s, so_nguoi_hien_tai = 0, nguoi_dai_dien = NULL WHERE ma_phong = %s", (new_status, self.room_data['ma_phong']))
            elif new_status == "Đang sửa chữa":
                cursor.execute("UPDATE Phong SET trang_thai = %s, so_nguoi_hien_tai = 0, nguoi_dai_dien = NULL WHERE ma_phong = %s", (new_status, self.room_data['ma_phong']))
            else: 
                cursor.execute("UPDATE Phong SET trang_thai = %s WHERE ma_phong = %s", (new_status, self.room_data['ma_phong']))
                
            self.db_conn.commit()
            QMessageBox.information(self, "Thành công", f"Đã chuyển trạng thái phòng thành: {new_status}")
            self.accept()
        except Exception as e:
            self.db_conn.rollback()
            QMessageBox.critical(self, "Lỗi", f"Không thể cập nhật:\n{e}")

    def closeEvent(self, event):
        self.accept()
        super().closeEvent(event)

# ==========================================
# TAB 1: QUẢN LÝ PHÒNG TRỌ
# ==========================================
class RoomTab(QWidget):
    def __init__(self, db_conn):
        super().__init__()
        self.db_conn = db_conn
        self.setup_ui()

    def setup_ui(self):
        layout = QVBoxLayout(self)
        header_layout = QHBoxLayout()
        self.btn_add_room = QPushButton("+ Thêm phòng mới")
        self.btn_add_room.setStyleSheet("background-color: #28a745; color: white; padding: 10px; font-weight: bold; border-radius: 5px;")
        self.btn_add_room.setCursor(Qt.PointingHandCursor)
        self.btn_add_room.clicked.connect(self.open_add_dialog)
        header_layout.addWidget(self.btn_add_room, alignment=Qt.AlignLeft)
        
        self.lbl_stats = QLabel("Đang tải dữ liệu...")
        self.lbl_stats.setFont(QFont("Arial", 11, QFont.Bold))
        header_layout.addWidget(self.lbl_stats, alignment=Qt.AlignRight)
        
        layout.addLayout(header_layout)

        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setStyleSheet("QScrollArea { border: none; background-color: transparent; }")
        
        self.grid_widget = QWidget()
        self.grid_layout = QGridLayout(self.grid_widget)
        self.grid_layout.setSpacing(15)
        scroll_area.setWidget(self.grid_widget)
        
        layout.addWidget(scroll_area)
        self.load_rooms()

    def load_rooms(self):
        for i in reversed(range(self.grid_layout.count())): 
            widget = self.grid_layout.itemAt(i).widget()
            if widget: widget.setParent(None)

        try:
            cursor = self.db_conn.cursor(dictionary=True)
            cursor.execute("SELECT * FROM Phong")
            rooms = cursor.fetchall()
            
            row, col = 0, 0
            trong, da_thue, sua_chua = 0, 0, 0

            for room in rooms:
                if room['trang_thai'] == 'Trống': trong += 1
                elif room['trang_thai'] == 'Đang sửa chữa': sua_chua += 1
                else: da_thue += 1

                card = QFrame()
                card.setFixedSize(280, 180)
                
                if room['trang_thai'] == 'Trống': bg_color, border_color = "#ffffff", "#cccccc"
                elif room['trang_thai'] == 'Đang sửa chữa': bg_color, border_color = "#fff3cd", "#ffeeba" 
                else: bg_color, border_color = "#d4edda", "#c3e6cb" 
                    
                card.setStyleSheet(f"QFrame {{ background-color: {bg_color}; border: 1px solid {border_color}; border-radius: 8px; }}")
                card_layout = QVBoxLayout(card)
                
                lbl_ma = QLabel(f"Phòng: {room['ma_phong']} ({room['trang_thai']})")
                lbl_ma.setFont(QFont("Arial", 12, QFont.Bold))
                lbl_ma.setWordWrap(True)
                lbl_ma.setStyleSheet("border: none;")
                
                lbl_gia = QLabel(f"Giá: {room['gia_thue']:,} ₫")
                lbl_gia.setStyleSheet("border: none; color: #dc3545; font-weight: bold;")
                
                nguoi_dd = room['nguoi_dai_dien'] if room['nguoi_dai_dien'] else "(Không có)"
                lbl_dd = QLabel(f"Đại diện: {nguoi_dd}")
                lbl_dd.setStyleSheet("border: none;")
                
                lbl_nguoi = QLabel(f"Số người: {room['so_nguoi_hien_tai']} / {room['so_nguoi_toi_da']}")
                lbl_nguoi.setStyleSheet("border: none;")

                card_layout.addWidget(lbl_ma)
                card_layout.addWidget(lbl_gia)
                card_layout.addWidget(lbl_dd)
                card_layout.addWidget(lbl_nguoi)
                card_layout.addStretch()

                btn_layout = QHBoxLayout()
                btn_layout.setSpacing(5)
                
                btn_quan_ly = QPushButton("Quản lý / Trạng thái")
                btn_quan_ly.setStyleSheet("background-color: #007bff; color: white; border: none; padding: 7px; border-radius: 3px; font-weight: bold;")
                btn_quan_ly.clicked.connect(lambda checked, r=room: self.open_manage_dialog(r))
                btn_layout.addWidget(btn_quan_ly)
                

                card_layout.addLayout(btn_layout)
                self.grid_layout.addWidget(card, row, col)
                col += 1
                if col > 2:
                    col = 0
                    row += 1

            self.lbl_stats.setText(f"🟢 Trống: {trong}   |   🔵 Đang thuê: {da_thue}   |   🟡 Sửa chữa: {sua_chua}")
        except Exception as e:
            QMessageBox.warning(self, "Lỗi", f"Không thể tải dữ liệu phòng: {e}")

    def open_add_dialog(self):
        dialog = AddRoomDialog(self.db_conn, self)
        if dialog.exec_() == QDialog.Accepted:
            self.load_rooms()

    def open_manage_dialog(self, room_data):
        dialog = TenantManagementDialog(self.db_conn, room_data, self)
        if dialog.exec_() == QDialog.Accepted:
            self.load_rooms()

# ==========================================
# TAB 2: DỊCH VỤ & ĐIỆN NƯỚC (QUẢN LÝ HÓA ĐƠN)
# ==========================================
class ServiceTab(QWidget):
    def __init__(self, db_conn):
        super().__init__()
        self.db_conn = db_conn
        self.setup_ui()

    def setup_ui(self):
        layout = QVBoxLayout(self)
        now = datetime.now()
        current_month = now.month
        current_year = now.year

        header_layout = QHBoxLayout()
        
        lbl_thang = QLabel("<b>Chọn Tháng:</b>")
        self.cb_thang = QComboBox()
        self.cb_thang.addItems([str(i) for i in range(1, 13)])
        self.cb_thang.setCurrentIndex(current_month - 1)
        
        lbl_nam = QLabel("<b>Năm:</b>")
        self.cb_nam = QComboBox()
        years = [str(y) for y in range(current_year - 1, current_year + 5)]
        self.cb_nam.addItems(years)
        self.cb_nam.setCurrentText(str(current_year))
        
        lbl_han = QLabel("<b>Hạn thanh toán:</b>")
        self.date_han_chot = QDateEdit()
        self.date_han_chot.setCalendarPopup(True)
        self.date_han_chot.setDisplayFormat("dd/MM/yyyy")
        
        btn_load = QPushButton("Lọc & Tải danh sách")
        btn_load.setStyleSheet("background-color: #007bff; color: white; font-weight: bold; padding: 6px 20px; border-radius: 4px;")
        btn_load.clicked.connect(self.update_deadline_and_load)
        
        # TỰ ĐỘNG CẬP NHẬT KHI ĐỔI THÁNG/NĂM
        self.cb_thang.currentIndexChanged.connect(self.update_deadline_and_load)
        self.cb_nam.currentIndexChanged.connect(self.update_deadline_and_load)
        
        header_layout.addWidget(lbl_thang)
        header_layout.addWidget(self.cb_thang)
        header_layout.addSpacing(15)
        header_layout.addWidget(lbl_nam)
        header_layout.addWidget(self.cb_nam)
        header_layout.addSpacing(20)
        header_layout.addWidget(lbl_han)
        header_layout.addWidget(self.date_han_chot)
        header_layout.addSpacing(15)
        header_layout.addWidget(btn_load)
        header_layout.addStretch()
        
        layout.addLayout(header_layout)
        layout.addSpacing(10)

        self.table = QTableWidget()
        self.table.setColumnCount(6)
        self.table.setHorizontalHeaderLabels(["Mã Phòng", "Điện cũ", "Điện mới", "Nước cũ", "Nước mới", "Hành động"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        layout.addWidget(self.table)
        
        lbl_note = QLabel("<i>Lưu ý: Chỉ số cũ được lấy từ 'Điện/Nước mới' của tháng trước đó. Hạn thanh toán tự nhảy sang mùng 5 tháng kế tiếp.</i>")
        lbl_note.setStyleSheet("color: #666; font-size: 11px;")
        layout.addWidget(lbl_note)

        self.update_deadline_and_load()

    def update_deadline_and_load(self):
        thang = int(self.cb_thang.currentText())
        nam = int(self.cb_nam.currentText())
        
        thang_han = thang + 1
        nam_han = nam
        if thang_han > 12:
            thang_han = 1
            nam_han += 1
            
        self.date_han_chot.setDate(QDate(nam_han, thang_han, 5))
        self.load_rented_rooms()

    def load_rented_rooms(self):
        thang = int(self.cb_thang.currentText())
        nam = int(self.cb_nam.currentText())

        try:
            self.table.setRowCount(0)
            cursor = self.db_conn.cursor(dictionary=True)
            cursor.execute("SELECT ma_phong, gia_thue FROM Phong WHERE trang_thai = 'Đang cho thuê'")
            rooms = cursor.fetchall()

            if not rooms: return

            self.table.setRowCount(len(rooms))
            
            now = datetime.now()
            is_future = nam > now.year or (nam == now.year and thang > now.month)
            is_past = self.date_han_chot.date() < QDate.currentDate()
            is_locked = is_future or is_past

            for row, room in enumerate(rooms):
                ma_phong = room['ma_phong']
                cursor.execute("SELECT * FROM HoaDon WHERE ma_phong = %s AND thang = %s AND nam = %s", (ma_phong, thang, nam))
                hd_ton_tai = cursor.fetchone()

                d_cu, d_moi, n_cu, n_moi = "", "", "", ""
                
                # Biến lưu trạng thái thanh toán
                trang_thai = "Chưa thu"
                khach_da_bam = 0

                if hd_ton_tai:
                    d_cu, d_moi = str(hd_ton_tai['dien_cu']), str(hd_ton_tai['dien_moi'])
                    n_cu, n_moi = str(hd_ton_tai['nuoc_cu']), str(hd_ton_tai['nuoc_moi'])
                    trang_thai = hd_ton_tai.get('trang_thai', 'Chưa thu')
                    khach_da_bam = hd_ton_tai.get('khach_da_bam_pay', 0)
                else:
                    t_truoc = thang - 1 if thang > 1 else 12
                    n_truoc = nam if thang > 1 else nam - 1
                    cursor.execute("SELECT dien_moi, nuoc_moi FROM HoaDon WHERE ma_phong = %s AND thang = %s AND nam = %s", (ma_phong, t_truoc, n_truoc))
                    hd_truoc = cursor.fetchone()
                    if hd_truoc:
                        d_cu, n_cu = str(hd_truoc['dien_moi']), str(hd_truoc['nuoc_moi'])

                item_ma = QTableWidgetItem(ma_phong)
                item_ma.setFlags(Qt.ItemIsEnabled)
                item_ma.setTextAlignment(Qt.AlignCenter)
                self.table.setItem(row, 0, item_ma)
                
                item_d_cu = QTableWidgetItem(d_cu)
                item_d_moi = QTableWidgetItem(d_moi)
                item_n_cu = QTableWidgetItem(n_cu)
                item_n_moi = QTableWidgetItem(n_moi)
                
                if is_locked:
                    item_d_cu.setFlags(item_d_cu.flags() & ~Qt.ItemIsEditable)
                    item_d_moi.setFlags(item_d_moi.flags() & ~Qt.ItemIsEditable)
                    item_n_cu.setFlags(item_n_cu.flags() & ~Qt.ItemIsEditable)
                    item_n_moi.setFlags(item_n_moi.flags() & ~Qt.ItemIsEditable)

                self.table.setItem(row, 1, item_d_cu)
                self.table.setItem(row, 2, item_d_moi)
                self.table.setItem(row, 3, item_n_cu)
                self.table.setItem(row, 4, item_n_moi)

                # --- XỬ LÝ NÚT BẤM DỰA VÀO TRẠNG THÁI ---
                btn_action = QPushButton()
                
                if trang_thai == 'Đã thu':
                    btn_action.setText("✅ Đã thanh toán")
                    btn_action.setStyleSheet("background-color: #28a745; color: white; border-radius: 3px; padding: 4px; font-weight: bold;")
                    btn_action.setEnabled(False)
                    
                elif khach_da_bam == 1:
                    btn_action.setText("💰 Xác nhận nhận tiền")
                    btn_action.setStyleSheet("background-color: #ffc107; color: black; border-radius: 3px; padding: 4px; font-weight: bold;")
                    # Gọi hàm xác nhận thu tiền thay vì chốt hóa đơn
                    btn_action.clicked.connect(lambda checked, m=ma_phong: self.xac_nhan_thu_tien(m, thang, nam))
                    
                else:
                    btn_action.setText("Chốt Hóa Đơn")
                    if is_locked:
                        btn_action.setStyleSheet("background-color: #cccccc; color: #666666; border-radius: 3px; padding: 4px; font-weight: bold;")
                        btn_action.setEnabled(False)
                    else:
                        btn_action.setStyleSheet("background-color: #007bff; color: white; border-radius: 3px; padding: 4px; font-weight: bold;")
                        btn_action.clicked.connect(lambda checked, r=row, m=ma_phong, g=room['gia_thue']: self.chot_hoa_don(r, m, g))

                self.table.setCellWidget(row, 5, btn_action)

        except Exception as e:
            QMessageBox.critical(self, "Lỗi Database", f"Không thể tải dữ liệu: {e}")

    def chot_hoa_don(self, row, ma_phong, gia_thue):
        try:
            dien_cu_s = self.table.item(row, 1).text().strip() if self.table.item(row, 1) else ""
            dien_moi_s = self.table.item(row, 2).text().strip() if self.table.item(row, 2) else ""
            nuoc_cu_s = self.table.item(row, 3).text().strip() if self.table.item(row, 3) else ""
            nuoc_moi_s = self.table.item(row, 4).text().strip() if self.table.item(row, 4) else ""

            if not (dien_cu_s.isdigit() and dien_moi_s.isdigit() and nuoc_cu_s.isdigit() and nuoc_moi_s.isdigit()):
                QMessageBox.warning(self, "Lỗi", "Vui lòng nhập đầy đủ các chỉ số điện/nước (chỉ nhập số)!")
                return

            d_cu, d_moi, n_cu, n_moi = int(dien_cu_s), int(dien_moi_s), int(nuoc_cu_s), int(nuoc_moi_s)
            
            if d_moi < d_cu or n_moi < n_cu:
                QMessageBox.warning(self, "Lỗi", "Chỉ số MỚI không được nhỏ hơn chỉ số CŨ!")
                return

            thang = int(self.cb_thang.currentText())
            nam = int(self.cb_nam.currentText())
            
            now = datetime.now()
            if nam > now.year or (nam == now.year and thang > now.month):
                QMessageBox.warning(self, "Lỗi thời gian", "Không thể tạo hóa đơn cho các tháng ở tương lai!")
                return
                
            if self.date_han_chot.date() < QDate.currentDate():
                QMessageBox.warning(self, "Lỗi thời gian", "Hạn thanh toán đã qua (ngày trong quá khứ)!\nVui lòng chọn lại trên lịch.")
                return

            han_chot_db = self.date_han_chot.date().toString("yyyy-MM-dd") 
            han_chot_display = self.date_han_chot.date().toString("dd/MM/yyyy") 

            # --- LẤY TẤT CẢ GIÁ TRỊ TỪ BẢNG CẤU HÌNH ---
            cursor = self.db_conn.cursor(dictionary=True)
            cursor.execute("SELECT ten_cau_hinh, gia_tri FROM CauHinh")
            configs = {r['ten_cau_hinh']: r['gia_tri'] for r in cursor.fetchall()}
            
            gia_dien = configs.get('gia_dien', 0)
            gia_nuoc = configs.get('gia_nuoc', 0)
            phi_rac = configs.get('phi_rac', 0)
            phi_wifi = configs.get('phi_wifi', 0)
            phi_xe = configs.get('phi_xe', 0)

            # --- TÍNH TIỀN ---
            t_dien = (d_moi - d_cu) * gia_dien
            t_nuoc = (n_moi - n_cu) * gia_nuoc
            tong = gia_thue + t_dien + t_nuoc + phi_rac + phi_wifi + phi_xe

            msg = f"PHÒNG {ma_phong} - HÓA ĐƠN THÁNG {thang}/{nam}\n"
            msg += f"- Tiền phòng: {gia_thue:,}đ\n"
            msg += f"- Tiền điện: {t_dien:,}đ\n"
            msg += f"- Tiền nước: {t_nuoc:,}đ\n"
            msg += f"- Phụ phí (Rác/Wifi/Xe): {phi_rac:,}đ / {phi_wifi:,}đ / {phi_xe:,}đ\n"
            msg += "----------------------\n"
            msg += f"TỔNG CỘNG: {tong:,}đ\n"
            msg += f"Hạn thanh toán: {han_chot_display}\n\n"
            msg += "Xác nhận lưu hóa đơn này?"

            if QMessageBox.question(self, "Xác nhận", msg) == QMessageBox.Yes:
                cursor = self.db_conn.cursor()
                cursor.execute("SELECT id FROM HoaDon WHERE ma_phong=%s AND thang=%s AND nam=%s", (ma_phong, thang, nam))
                res = cursor.fetchone()
                
                if res:
                    # UPDATE ĐẦY ĐỦ CÁC CỘT PHỤ PHÍ
                    cursor.execute("""UPDATE HoaDon SET dien_cu=%s, dien_moi=%s, nuoc_cu=%s, nuoc_moi=%s, 
                                     tien_dien=%s, tien_nuoc=%s, tien_phong=%s, tong_tien=%s, han_thanh_toan=%s,
                                     phi_rac=%s, phi_wifi=%s, phi_xe=%s
                                     WHERE id=%s""",
                                  (d_cu, d_moi, n_cu, n_moi, t_dien, t_nuoc, gia_thue, tong, han_chot_db, 
                                   phi_rac, phi_wifi, phi_xe, res['id'] if isinstance(res, dict) else res[0]))
                else:
                    # INSERT ĐẦY ĐỦ CÁC CỘT PHỤ PHÍ
                    cursor.execute("""INSERT INTO HoaDon (ma_phong, thang, nam, dien_cu, dien_moi, nuoc_cu, nuoc_moi, 
                                     tien_dien, tien_nuoc, tien_phong, tong_tien, trang_thai, han_thanh_toan,
                                     phi_rac, phi_wifi, phi_xe) 
                                     VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, 'Chưa thu', %s, %s, %s, %s)""",
                                  (ma_phong, thang, nam, d_cu, d_moi, n_cu, n_moi, t_dien, t_nuoc, gia_thue, tong, 
                                   han_chot_db, phi_rac, phi_wifi, phi_xe))
                
                self.db_conn.commit()
                QMessageBox.information(self, "Thành công", "Đã chốt hóa đơn thành công!")
        except Exception as e:
            self.db_conn.rollback()
            QMessageBox.critical(self, "Lỗi", f"Lỗi khi lưu hóa đơn: {e}")
    def xac_nhan_thu_tien(self, ma_phong, thang, nam):
        reply = QMessageBox.question(self, "Xác nhận", 
                                     f"Bạn có chắc chắn đã nhận đủ tiền phòng {ma_phong} tháng {thang}/{nam} chưa?", 
                                     QMessageBox.Yes | QMessageBox.No)
        
        if reply == QMessageBox.Yes:
            try:
                cursor = self.db_conn.cursor()
                # Cập nhật trạng thái và RESET luôn cờ báo của khách
                cursor.execute("""
                    UPDATE HoaDon 
                    SET trang_thai = 'Đã thu', khach_da_bam_pay = 0 
                    WHERE ma_phong = %s AND thang = %s AND nam = %s
                """, (ma_phong, thang, nam))
                
                self.db_conn.commit()
                QMessageBox.information(self, "Thành công", f"Đã xác nhận thu tiền phòng {ma_phong}!")
                
                # Load lại bảng để cập nhật giao diện (Nút chuyển thành ✅ Đã thanh toán)
                self.load_rented_rooms()
            except Exception as e:
                self.db_conn.rollback()
                QMessageBox.critical(self, "Lỗi", f"Không thể cập nhật trạng thái: {e}")
# ==========================================
# CỬA SỔ ADMIN CHÍNH (SIDEBAR + ĐIỀU HƯỚNG)
# ==========================================
class DashboardTab(QWidget):
    def __init__(self, db_conn):
        super().__init__()
        self.db_conn = db_conn
        self.setup_ui()

    def setup_ui(self):
        layout = QVBoxLayout(self)
        
        lbl_title = QLabel("TỔNG QUAN TÌNH HÌNH KINH DOANH")
        lbl_title.setFont(QFont("Arial", 16, QFont.Bold))
        lbl_title.setAlignment(Qt.AlignCenter)
        layout.addWidget(lbl_title)
        layout.addSpacing(20)

        # Layout chính chia làm 2 cột: Trái (Thẻ số liệu), Phải (Biểu đồ)
        main_content = QHBoxLayout()
        
        # --- CỘT TRÁI: CÁC THẺ THỐNG KÊ ---
        grid_stats = QGridLayout()
        self.card_doanh_thu = self.create_stat_card("Doanh thu tháng này", "0 ₫", "#28a745")
        self.card_no = self.create_stat_card("Hóa đơn chưa thu", "0", "#dc3545")
        self.card_khach = self.create_stat_card("Tổng khách đang ở", "0", "#17a2b8")
        self.card_phong = self.create_stat_card("Phòng trống", "0", "#ffc107")

        grid_stats.addWidget(self.card_doanh_thu, 0, 0)
        grid_stats.addWidget(self.card_no, 0, 1)
        grid_stats.addWidget(self.card_khach, 1, 0)
        grid_stats.addWidget(self.card_phong, 1, 1)
        main_content.addLayout(grid_stats, 2) # Chiếm 2 phần diện tích

        # --- CỘT PHẢI: BIỂU ĐỒ TRÒN ---
        self.series = QPieSeries()
        self.chart = QChart()
        self.chart.addSeries(self.series)
        self.chart.setTitle("Tỷ lệ trạng thái phòng")
        self.chart.setAnimationOptions(QChart.SeriesAnimations)
        self.chart.legend().setAlignment(Qt.AlignBottom)

        self.chart_view = QChartView(self.chart)
        self.chart_view.setRenderHint(QPainter.Antialiasing)
        self.chart_view.setMinimumWidth(400)
        main_content.addWidget(self.chart_view, 3) # Chiếm 3 phần diện tích

        layout.addLayout(main_content)
        
        # Nút cập nhật
        btn_refresh = QPushButton("🔄 Cập nhật dữ liệu")
        btn_refresh.setStyleSheet("background-color: #6c757d; color: white; padding: 10px; font-weight: bold; border-radius: 5px;")
        btn_refresh.setCursor(Qt.PointingHandCursor)
        btn_refresh.clicked.connect(self.load_data)
        layout.addWidget(btn_refresh, alignment=Qt.AlignCenter)

        self.load_data()

    def create_stat_card(self, title, value, color):
        card = QFrame()
        card.setStyleSheet(f"background-color: white; border: 2px solid {color}; border-radius: 10px;")
        card.setFixedHeight(130)
        
        card_layout = QVBoxLayout(card)
        lbl_title = QLabel(title)
        lbl_title.setFont(QFont("Arial", 10, QFont.Bold))
        lbl_title.setStyleSheet("border: none; color: #555;")
        lbl_title.setAlignment(Qt.AlignCenter)
        
        lbl_value = QLabel(value)
        lbl_value.setFont(QFont("Arial", 18, QFont.Bold))
        lbl_value.setStyleSheet(f"border: none; color: {color};")
        lbl_value.setAlignment(Qt.AlignCenter)
        
        card.lbl_value = lbl_value 
        card_layout.addWidget(lbl_title)
        card_layout.addWidget(lbl_value)
        return card

    def load_data(self):
        try:
            cursor = self.db_conn.cursor(dictionary=True)
            now = datetime.now()
            
            # 1. Cập nhật các thẻ số liệu
            cursor.execute("SELECT SUM(tong_tien) as total FROM HoaDon WHERE thang = %s AND nam = %s AND trang_thai = 'Đã thu'", (now.month, now.year))
            doanh_thu = cursor.fetchone()['total']
            self.card_doanh_thu.lbl_value.setText(f"{int(doanh_thu or 0):,} ₫")
            
            cursor.execute("SELECT COUNT(*) as count FROM HoaDon WHERE trang_thai = 'Chưa thu'")
            self.card_no.lbl_value.setText(str(cursor.fetchone()['count']))
            
            cursor.execute("SELECT SUM(so_nguoi_hien_tai) as count FROM Phong")
            khach = cursor.fetchone()['count']
            self.card_khach.lbl_value.setText(str(int(khach or 0)))

            # 2. Xử lý dữ liệu cho BIỂU ĐỒ TRÒN (Có thêm Phần trăm)
            cursor.execute("SELECT trang_thai, COUNT(*) as count FROM Phong GROUP BY trang_thai")
            rows = cursor.fetchall()
            
            stats = {"Trống": 0, "Đang cho thuê": 0, "Đang sửa chữa": 0}
            tong_so_phong = 0
            
            for r in rows:
                if r['trang_thai'] in stats:
                    stats[r['trang_thai']] = r['count']
                tong_so_phong += r['count']

            # Cập nhật số phòng trống lên Thẻ bên trái
            self.card_phong.lbl_value.setText(str(stats["Trống"]))

            # Xóa dữ liệu cũ của biểu đồ
            self.series.clear()
            
            # Hàm tính phần trăm nhỏ gọn
            def get_label(ten, so_luong, tong):
                if tong == 0 or so_luong == 0: 
                    return f"{ten} (0)"
                phan_tram = (so_luong / tong) * 100
                return f"{ten}: {so_luong} ({phan_tram:.1f}%)"

            # Thêm các miếng bánh với Nhãn đã có %
            slice_trong = self.series.append(get_label("Trống", stats['Trống'], tong_so_phong), stats['Trống'])
            slice_thue = self.series.append(get_label("Đang thuê", stats['Đang cho thuê'], tong_so_phong), stats['Đang cho thuê'])
            slice_sua = self.series.append(get_label("Sửa chữa", stats['Đang sửa chữa'], tong_so_phong), stats['Đang sửa chữa'])

            # Set màu cho các miếng bánh
            slice_trong.setBrush(Qt.yellow)      
            slice_thue.setBrush(Qt.green)       
            slice_sua.setBrush(Qt.red)         

            # Bật hiển thị chữ (Label) cho tất cả các miếng bánh có dữ liệu
            if stats['Trống'] > 0: slice_trong.setLabelVisible(True)
            if stats['Đang cho thuê'] > 0: 
                slice_thue.setLabelVisible(True)
                slice_thue.setExploded(False) # Làm miếng bánh Đang thuê nổ (tách) ra một chút cho đẹp
            if stats['Đang sửa chữa'] > 0: slice_sua.setLabelVisible(True)

        except Exception as e:
            print("Lỗi load dashboard:", e)
class SettingsTab(QWidget):
    def __init__(self, db_conn):
        super().__init__()
        self.db_conn = db_conn
        self.setup_ui()

    def setup_ui(self):
        layout = QVBoxLayout(self)
        
        lbl_title = QLabel("CÀI ĐẶT ĐƠN GIÁ DỊCH VỤ")
        lbl_title.setFont(QFont("Arial", 16, QFont.Bold))
        lbl_title.setAlignment(Qt.AlignCenter)
        layout.addWidget(lbl_title)
        layout.addSpacing(20)
        
        # Form nhập liệu căn giữa
        form_widget = QWidget()
        form_layout = QFormLayout(form_widget)
        
        self.spin_dien = QSpinBox()
        self.spin_dien.setMaximum(20000)
        self.spin_dien.setSingleStep(100)
        self.spin_dien.setStyleSheet("padding: 5px; font-size: 14px;")

        self.spin_nuoc = QSpinBox()
        self.spin_nuoc.setMaximum(100000)
        self.spin_nuoc.setSingleStep(1000)
        self.spin_nuoc.setStyleSheet("padding: 5px; font-size: 14px;")

        # Thêm 3 ô nhập phụ phí
        self.spin_rac = QSpinBox()
        self.spin_rac.setMaximum(1000000)
        self.spin_rac.setSingleStep(5000)
        self.spin_rac.setStyleSheet("padding: 5px; font-size: 14px;")

        self.spin_wifi = QSpinBox()
        self.spin_wifi.setMaximum(1000000)
        self.spin_wifi.setSingleStep(10000)
        self.spin_wifi.setStyleSheet("padding: 5px; font-size: 14px;")

        self.spin_xe = QSpinBox()
        self.spin_xe.setMaximum(1000000)
        self.spin_xe.setSingleStep(10000)
        self.spin_xe.setStyleSheet("padding: 5px; font-size: 14px;")
        
        form_layout.addRow(QLabel("<b>Giá Điện (VNĐ/chữ):</b>"), self.spin_dien)
        form_layout.addRow(QLabel("<b>Giá Nước (VNĐ/khối):</b>"), self.spin_nuoc)
        form_layout.addRow(QLabel("<b>Phí Rác (VNĐ/tháng):</b>"), self.spin_rac)
        form_layout.addRow(QLabel("<b>Phí Wifi (VNĐ/tháng):</b>"), self.spin_wifi)
        form_layout.addRow(QLabel("<b>Phí Gửi Xe (VNĐ/xe):</b>"), self.spin_xe)
        
        # Căn giữa form
        h_layout = QHBoxLayout()
        h_layout.addStretch()
        h_layout.addWidget(form_widget)
        h_layout.addStretch()
        
        layout.addLayout(h_layout)
        layout.addSpacing(20)
        
        btn_save = QPushButton("💾 Lưu Cài Đặt")
        btn_save.setStyleSheet("background-color: #28a745; color: white; padding: 10px 30px; font-weight: bold; border-radius: 5px;")
        btn_save.setCursor(Qt.PointingHandCursor)
        btn_save.clicked.connect(self.save_settings)
        
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        btn_layout.addWidget(btn_save)
        btn_layout.addStretch()
        
        layout.addLayout(btn_layout)
        layout.addStretch()
        
        self.load_settings()

    def load_settings(self):
        try:
            cursor = self.db_conn.cursor(dictionary=True)
            cursor.execute("SELECT ten_cau_hinh, gia_tri FROM CauHinh")
            for row in cursor.fetchall():
                if row['ten_cau_hinh'] == 'gia_dien': self.spin_dien.setValue(row['gia_tri'])
                elif row['ten_cau_hinh'] == 'gia_nuoc': self.spin_nuoc.setValue(row['gia_tri'])
                elif row['ten_cau_hinh'] == 'phi_rac': self.spin_rac.setValue(row['gia_tri'])
                elif row['ten_cau_hinh'] == 'phi_wifi': self.spin_wifi.setValue(row['gia_tri'])
                elif row['ten_cau_hinh'] == 'phi_xe': self.spin_xe.setValue(row['gia_tri'])
        except Exception as e:
            print("Lỗi load cài đặt:", e)

    def save_settings(self):
        try:
            cursor = self.db_conn.cursor()
            cursor.execute("UPDATE CauHinh SET gia_tri = %s WHERE ten_cau_hinh = 'gia_dien'", (self.spin_dien.value(),))
            cursor.execute("UPDATE CauHinh SET gia_tri = %s WHERE ten_cau_hinh = 'gia_nuoc'", (self.spin_nuoc.value(),))
            cursor.execute("UPDATE CauHinh SET gia_tri = %s WHERE ten_cau_hinh = 'phi_rac'", (self.spin_rac.value(),))
            cursor.execute("UPDATE CauHinh SET gia_tri = %s WHERE ten_cau_hinh = 'phi_wifi'", (self.spin_wifi.value(),))
            cursor.execute("UPDATE CauHinh SET gia_tri = %s WHERE ten_cau_hinh = 'phi_xe'", (self.spin_xe.value(),))
            self.db_conn.commit()
            QMessageBox.information(self, "Thành công", "Đã lưu đơn giá mới!\nHóa đơn từ bây giờ sẽ được tính theo giá này.")
        except Exception as e:
            self.db_conn.rollback()
            QMessageBox.critical(self, "Lỗi Database", f"Không thể lưu cài đặt:\n{e}")
class AdminWindow(QMainWindow):
    def __init__(self, db_conn, logout_callback=None):
        super().__init__()
        self.db_conn = db_conn
        self.logout_callback = logout_callback
        self.setWindowTitle("Quản Lý Nhà Trọ - Admin")
        self.resize(1200, 750)
        self.setup_ui()

    def setup_ui(self):
        main_widget = QWidget()
        main_layout = QHBoxLayout(main_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        self.sidebar = QFrame()
        self.sidebar.setFixedWidth(220)
        self.sidebar.setStyleSheet("""
            QFrame { background-color: #2c3e50; }
            QPushButton { color: #ecf0f1; border: none; padding: 12px 20px; text-align: left; font-size: 14px; font-weight: bold; }
            QPushButton:hover { background-color: #34495e; }
            QPushButton:checked { background-color: #2980b9; border-left: 5px solid #3498db; }
        """)
        sidebar_layout = QVBoxLayout(self.sidebar)
        sidebar_layout.setContentsMargins(0, 20, 0, 20)
        
        lbl_logo = QLabel("HỆ THỐNG\nQUẢN LÝ TRỌ")
        lbl_logo.setAlignment(Qt.AlignCenter)
        lbl_logo.setStyleSheet("color: white; font-size: 18px; font-weight: bold; margin-bottom: 20px;")
        sidebar_layout.addWidget(lbl_logo)

        self.nav_buttons = []
        self.btn_dashboard = self.create_nav_btn("📊 Tổng quan", 0)
        self.btn_rooms = self.create_nav_btn("🏠 Quản lý phòng", 1)
        self.btn_services = self.create_nav_btn("💧 Dịch vụ & Điện nước", 2)
        self.btn_settings = self.create_nav_btn("⚙️ Cài đặt", 3)

        sidebar_layout.addWidget(self.btn_dashboard)
        sidebar_layout.addWidget(self.btn_rooms)
        sidebar_layout.addWidget(self.btn_services)
        sidebar_layout.addWidget(self.btn_settings)
        sidebar_layout.addStretch()

        btn_logout = QPushButton("🚪 Đăng xuất")
        btn_logout.setStyleSheet("color: #e74c3c; font-weight: bold; padding: 12px 20px; text-align: left; border: none;")
        btn_logout.setCursor(Qt.PointingHandCursor)
        btn_logout.clicked.connect(self.logout)
        sidebar_layout.addWidget(btn_logout)

        self.stacked_widget = QStackedWidget()
        self.stacked_widget.setStyleSheet("QStackedWidget { background-color: #f4f6f9; }")
        
        self.page_dashboard = DashboardTab(self.db_conn)
        self.page_rooms = RoomTab(self.db_conn)
        self.page_services = ServiceTab(self.db_conn)
        self.page_settings = SettingsTab(self.db_conn)

        self.stacked_widget.addWidget(self.page_dashboard)
        self.stacked_widget.addWidget(self.page_rooms)
        self.stacked_widget.addWidget(self.page_services)
        self.stacked_widget.addWidget(self.page_settings)

        main_layout.addWidget(self.sidebar)
        main_layout.addWidget(self.stacked_widget)
        self.setCentralWidget(main_widget)
        
        self.btn_rooms.setChecked(True)
        self.stacked_widget.setCurrentIndex(1)

    def create_nav_btn(self, text, index):
        btn = QPushButton(text)
        btn.setCheckable(True)
        btn.setCursor(Qt.PointingHandCursor)
        btn.clicked.connect(lambda: self.switch_page(index, btn))
        self.nav_buttons.append(btn)
        return btn

    def switch_page(self, index, active_btn):
        for btn in self.nav_buttons:
            if btn != active_btn: btn.setChecked(False)
        active_btn.setChecked(True)
        self.stacked_widget.setCurrentIndex(index)
        if index == 1: self.page_rooms.load_rooms()
        elif index == 2: self.page_services.update_deadline_and_load()
        elif index == 3: self.page_settings.load_settings()

    def logout(self):
        self.close()
        if self.logout_callback: self.logout_callback()