"""指纹采集器入口。

功能：
1. 采集本机指纹（使用 SDK）。
2. 获取主机名、系统信息方便人工核对。
3. 导出为 JSON 文件。
4. 界面友好，防止闪退。
"""

import sys
import json
import socket
import platform
import os
from PyQt5.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QLabel, QPushButton, 
    QFileDialog, QMessageBox, QTextEdit, QGroupBox
)
from PyQt5.QtGui import QFont, QIcon
from PyQt5.QtCore import Qt
from PyQt5.QtSvg import QSvgWidget


def _resolve_asset_path(relative_path: str) -> str:
    if getattr(sys, "frozen", False):
        base_dir = getattr(sys, "_MEIPASS", os.path.dirname(sys.executable))
    else:
        base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))

    candidate = os.path.abspath(os.path.join(base_dir, relative_path))
    if os.path.exists(candidate):
        return candidate

    if getattr(sys, "frozen", False):
        exe_dir = os.path.dirname(sys.executable)
        candidate = os.path.abspath(os.path.join(exe_dir, relative_path))
        if os.path.exists(candidate):
            return candidate

    candidate = os.path.abspath(os.path.join(os.getcwd(), relative_path))
    if os.path.exists(candidate):
        return candidate

    return os.path.abspath(os.path.join(base_dir, relative_path))

def _setup_sdk_import_path() -> None:
    """设置SDK导入路径，兼容开发环境与PyInstaller打包环境。

    打包后通常没有`src`目录结构，因此通过以下策略定位SDK：
    - PyInstaller: 优先使用可执行文件所在目录（onefile解压目录由PyInstaller处理导入）
    - 开发环境: 使用当前文件的上级目录（src）
    """
    if getattr(sys, "frozen", False):
        base_dir = os.path.dirname(sys.executable)
    else:
        base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    sys.path.insert(0, base_dir)


_setup_sdk_import_path()
from verification_core.fingerprint import compute_fingerprint, get_fingerprint_factors


class CollectorApp(QWidget):
    def __init__(self):
        super().__init__()
        self.icon_path = _resolve_asset_path(os.path.join("assets", "img", "finger.svg"))
        self.setWindowTitle("设备指纹采集工具 (Collector)")
        if os.path.exists(self.icon_path):
            self.setWindowIcon(QIcon(self.icon_path))
        self.resize(500, 400)
        self.init_ui()
        self.collect_info()

    def init_ui(self):
        layout = QVBoxLayout()
        
        # 说明
        title = QLabel("请将生成的指纹文件发送给管理员")
        title.setFont(QFont("Microsoft YaHei", 12, QFont.Bold))
        layout.addWidget(title)

        # 信息展示区域
        self.info_group = QGroupBox("设备信息")
        info_layout = QVBoxLayout()
        self.info_text = QTextEdit()
        self.info_text.setReadOnly(True)
        info_layout.addWidget(self.info_text)
        self.info_group.setLayout(info_layout)
        layout.addWidget(self.info_group)

        # 按钮
        self.btn_save = QPushButton("导出指纹文件 (JSON)")
        self.btn_save.setFixedHeight(40)
        self.btn_save.clicked.connect(self.save_json)
        layout.addWidget(self.btn_save)

        self.setLayout(layout)

    def collect_info(self):
        try:
            self.factors = get_fingerprint_factors()
            self.fingerprint = compute_fingerprint()
            self.hostname = socket.gethostname()
            self.platform_info = platform.platform()
            
            factor_lines = []
            for k in sorted(self.factors.keys()):
                v = str(self.factors[k])
                factor_lines.append(f"{k}: {v}")

            display_text = (
                f"主机名: {self.hostname}\n"
                f"系统: {self.platform_info}\n"
                f"指纹: {self.fingerprint}\n"
                f"\n指纹因子:\n" + "\n".join(factor_lines) + "\n"
            )
            self.info_text.setText(display_text)
        except Exception as e:
            self.info_text.setText(f"获取信息失败: {str(e)}")
            self.btn_save.setEnabled(False)

    def save_json(self):
        default_name = f"{self.hostname}_fingerprint.json"
        path, _ = QFileDialog.getSaveFileName(
            self, "保存指纹文件", default_name, "JSON Files (*.json)"
        )
        if path:
            data = {
                "hostname": self.hostname,
                "platform": self.platform_info,
                "fingerprint": self.fingerprint,
                "factors": self.factors,
            }
            try:
                with open(path, "w", encoding="utf-8") as f:
                    json.dump(data, f, indent=4, ensure_ascii=False)
                QMessageBox.information(self, "成功", f"文件已保存至:\n{path}")
            except Exception as e:
                QMessageBox.critical(self, "错误", f"保存失败:\n{str(e)}")


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = CollectorApp()
    window.show()
    sys.exit(app.exec_())
