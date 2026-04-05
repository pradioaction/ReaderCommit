from PyQt5.QtWidgets import QLabel
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QPixmap
import os

class AppIcon(QLabel):
    """图标显示类，负责显示应用图标"""
    
    def __init__(self, parent=None, icon_path=None, size=20):
        super().__init__(parent)
        self.icon_path = icon_path
        self.size = size
        
        if icon_path and os.path.exists(icon_path):
            self.set_icon(icon_path, size)
    
    def set_icon(self, icon_path, size=None):
        """设置图标"""
        if size is None:
            size = self.size
        
        if icon_path and os.path.exists(icon_path):
            pixmap = QPixmap(icon_path)
            pixmap = pixmap.scaled(size, size, Qt.KeepAspectRatio, Qt.SmoothTransformation)
            self.setPixmap(pixmap)
            self.icon_path = icon_path
            self.size = size
    
    def set_size(self, size):
        """设置图标大小"""
        self.size = size
        if self.icon_path and os.path.exists(self.icon_path):
            self.set_icon(self.icon_path, size)