from PyQt5.QtWidgets import QLabel

class AppTitle(QLabel):
    """标题显示类，负责显示应用标题"""
    
    def __init__(self, parent=None, title=""):
        super().__init__(parent)
        self.title = title
        self.setStyleSheet("font-weight: bold; font-size: 12px;")
        if title:
            self.set_title(title)
    
    def set_title(self, title):
        """设置标题文本"""
        self.title = title
        self.setText(title)