"""证书生成器入口。

功能：
1. 导入指纹 JSON 文件。
2. 填写授权信息（用户、版本、期限等）。
3. 生成 .xinglic 授权文件。
"""

import sys
import json
import os
from PyQt5.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, 
    QLineEdit, QFileDialog, QMessageBox, QComboBox, QFormLayout, QGroupBox
)
from PyQt5.QtGui import QFont

# 临时调整 path
# sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

if getattr(sys, "frozen", False):
    # 打包后的环境，使用 sys.executable 的目录
    base_dir = os.path.dirname(sys.executable)
else:
    # 开发环境，使用 __file__ 的目录
    base_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(base_dir, "verification_core"))

from src.verification_core.license import LicenseData, write_license_file
from src.verification_core.fingerprint import compute_fingerprint_from_factors



class GeneratorApp(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("授权证书生成工具 (Generator)")
        self.resize(600, 500)
        self.fingerprint = ""
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout()

        # 1. 导入指纹
        fp_group = QGroupBox("1. 目标设备指纹")
        fp_layout = QVBoxLayout()
        
        load_btn = QPushButton("导入指纹文件 (JSON)")
        load_btn.clicked.connect(self.load_json)
        fp_layout.addWidget(load_btn)

        self.lbl_fp_info = QLabel("尚未导入指纹")
        self.lbl_fp_info.setStyleSheet("color: gray;")
        fp_layout.addWidget(self.lbl_fp_info)
        
        fp_group.setLayout(fp_layout)
        layout.addWidget(fp_group)

        # 2. 授权信息
        info_group = QGroupBox("2. 授权详情")
        form_layout = QFormLayout()

        self.input_user = QLineEdit()
        self.input_user.setPlaceholderText("例如: 张三")
        form_layout.addRow("授权用户:", self.input_user)

        ver_layout = QHBoxLayout()
        self.input_major = QLineEdit("1")
        self.input_minor = QLineEdit("0")
        ver_layout.addWidget(QLabel("Major:"))
        ver_layout.addWidget(self.input_major)
        ver_layout.addWidget(QLabel("Minor:"))
        ver_layout.addWidget(self.input_minor)
        form_layout.addRow("软件版本:", ver_layout)

        self.combo_type = QComboBox()
        self.combo_type.addItems(["专业版 (Professional)", "教育版 (Educational)", "个人版 (Personal)"])
        form_layout.addRow("授权类型:", self.combo_type)

        self.input_seats = QLineEdit("1")
        form_layout.addRow("授权数量:", self.input_seats)

        info_group.setLayout(form_layout)
        layout.addWidget(info_group)

        # 3. 生成按钮
        self.btn_gen = QPushButton("生成证书 (.xinglic)")
        self.btn_gen.setFixedHeight(50)
        self.btn_gen.setFont(QFont("Microsoft YaHei", 10, QFont.Bold))
        self.btn_gen.clicked.connect(self.generate_license)
        self.btn_gen.setEnabled(False)
        layout.addWidget(self.btn_gen)

        self.setLayout(layout)

    def load_json(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "选择指纹文件", "", "JSON Files (*.json)"
        )
        if path:
            try:
                with open(path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    self.fingerprint = data.get("fingerprint", "")
                    self.factors = data.get("factors", {}) or {}
                    hostname = data.get("hostname", "Unknown")
                    
                    if not self.fingerprint and self.factors:
                        self.fingerprint = self._recompute_fingerprint()

                    if not self.fingerprint:
                        raise ValueError("文件中未找到有效指纹或因子")

                    self.lbl_fp_info.setText(
                        f"已导入设备: {hostname}\n指纹: {self.fingerprint[:16]}..."
                    )
                    self.lbl_fp_info.setStyleSheet("color: green;")
                    self.btn_gen.setEnabled(True)
            except Exception as e:
                QMessageBox.critical(self, "错误", f"读取失败: {str(e)}")
                self.btn_gen.setEnabled(False)
                self.lbl_fp_info.setText("导入失败")
                self.lbl_fp_info.setStyleSheet("color: red;")

    def _recompute_fingerprint(self) -> str:
        """根据JSON中的因子重算指纹。

        Returns:
            指纹哈希字符串。
        """
        try:
            return compute_fingerprint_from_factors(self.factors)
        except Exception:
            return ""

    def generate_license(self):
        user = self.input_user.text().strip()
        if not user:
            QMessageBox.warning(self, "提示", "请输入授权用户名")
            return

        try:
            major = int(self.input_major.text())
            minor = int(self.input_minor.text())
            seats = int(self.input_seats.text())
        except ValueError:
            QMessageBox.warning(self, "提示", "版本号和数量必须为整数")
            return

        type_map = {0: 1, 1: 3, 2: 4} # Index to Type ID
        lic_type = type_map[self.combo_type.currentIndex()]

        data = LicenseData(
            license_type=lic_type,
            user_name=user,
            major=major,
            minor=minor,
            fingerprint=self.fingerprint,
            seats=seats
        )

        default_name = "app.xinglic"
        save_path, _ = QFileDialog.getSaveFileName(
            self, "保存证书", default_name, "License Files (*.xinglic)"
        )
        if save_path:
            try:
                write_license_file(data, save_path)
                QMessageBox.information(self, "成功", f"证书已生成:\n{save_path}")
            except Exception as e:
                QMessageBox.critical(self, "错误", f"生成失败: {str(e)}")


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = GeneratorApp()
    window.show()
    sys.exit(app.exec_())
