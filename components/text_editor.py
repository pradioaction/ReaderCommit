from PyQt5.QtWidgets import QWidget, QVBoxLayout, QTextEdit, QSizePolicy
from PyQt5.QtCore import QSize

class TextEditor(QWidget):
    def __init__(self):
        super().__init__()
        layout = QVBoxLayout()
        self.setLayout(layout)
        
        # 设置布局边距和间距
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        
        # 创建文本编辑控件
        self.text_edit = QTextEdit()
        self.text_edit.setPlainText("# 欢迎使用文本编辑器\n\n这是一个简单的文本编辑器，支持基本的文本编辑功能。")
        
        # 设置为只读模式，更适合显示文本
        self.text_edit.setReadOnly(True)
        
        # 设置大小策略，使其根据内容调整
        self.text_edit.setSizePolicy(QSizePolicy.Preferred, QSizePolicy.Minimum)
        self.text_edit.setMinimumSize(1, 1)
        
        # 自动调整高度
        self.text_edit.textChanged.connect(self.adjust_height)
        
        layout.addWidget(self.text_edit)
        
        # 初始调整高度
        self.adjust_height()
    
    def adjust_height(self):
        # 根据文本内容调整高度
        document = self.text_edit.document()
        document.adjustSize()
        height = int(document.size().height()) + 10  # 添加一些边距
        self.text_edit.setFixedHeight(height)
    
    def set_text(self, text):
        self.text_edit.setPlainText(text)
        self.adjust_height()
    
    def get_text(self):
        return self.text_edit.toPlainText()
    
    def sizeHint(self):
        # 返回基于文本内容的大小
        document = self.text_edit.document()
        document.adjustSize()
        width = 300  # 默认宽度
        height = int(document.size().height()) + 20  # 添加一些边距
        return QSize(width, height)
