from PyQt5.QtWidgets import QWidget, QHBoxLayout, QLabel, QPushButton
from PyQt5.QtCore import Qt, QSize

class PanelTitleBar(QWidget):
    def __init__(self, title):
        super().__init__()
        layout = QHBoxLayout()
        self.setLayout(layout)
        
        # 设置布局边距和间距，减少高度
        layout.setContentsMargins(6, 2, 6, 2)
        layout.setSpacing(4)
        
        # 标题标签
        self.title_label = QLabel(title)
        self.title_label.setStyleSheet("font-weight: bold; font-size: 10px;")
        layout.addWidget(self.title_label)
        
        # 占位符，用于将按钮推到右侧
        layout.addStretch()
        
        # 操作按钮
        self.collapse_button = QPushButton("-")
        self.collapse_button.setFixedSize(16, 16)
        self.collapse_button.setStyleSheet("font-size: 8px;")
        layout.addWidget(self.collapse_button)
    
    def sizeHint(self):
        # 返回一个较小的默认高度
        return QSize(self.width(), 20)
