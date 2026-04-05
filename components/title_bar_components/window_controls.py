from PyQt5.QtWidgets import QWidget, QHBoxLayout, QPushButton
from PyQt5.QtCore import pyqtSignal

class WindowControls(QWidget):
    """窗口控制按钮类，包含最小化、最大化/还原、关闭按钮"""
    minimize_clicked = pyqtSignal()
    maximize_clicked = pyqtSignal()
    close_clicked = pyqtSignal()
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.is_maximized = False
        
        # 创建布局
        layout = QHBoxLayout()
        self.setLayout(layout)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(4)
        
        # 最小化按钮
        self.minimize_button = QPushButton("_")
        self.minimize_button.setFixedSize(24, 24)
        self.minimize_button.setStyleSheet("font-size: 12px; padding: 0;")
        self.minimize_button.clicked.connect(self.minimize_clicked.emit)
        layout.addWidget(self.minimize_button)
        
        # 最大化/还原按钮
        self.maximize_button = QPushButton("□")
        self.maximize_button.setFixedSize(24, 24)
        self.maximize_button.setStyleSheet("font-size: 10px; padding: 0;")
        self.maximize_button.clicked.connect(self._on_maximize_clicked)
        layout.addWidget(self.maximize_button)
        
        # 关闭按钮
        self.close_button = QPushButton("×")
        self.close_button.setFixedSize(24, 24)
        self.close_button.setStyleSheet("font-size: 12px; padding: 0; color: #ff4444;")
        self.close_button.clicked.connect(self.close_clicked.emit)
        layout.addWidget(self.close_button)
    
    def _on_maximize_clicked(self):
        """处理最大化/还原按钮点击事件"""
        self.is_maximized = not self.is_maximized
        if self.is_maximized:
            self.maximize_button.setText("▢")
        else:
            self.maximize_button.setText("□")
        self.maximize_clicked.emit()
    
    def set_maximized(self, maximized):
        """设置窗口最大化状态"""
        self.is_maximized = maximized
        if maximized:
            self.maximize_button.setText("▢")
        else:
            self.maximize_button.setText("□")