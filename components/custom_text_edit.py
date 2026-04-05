from PyQt5.QtWidgets import QTextEdit
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont, QPalette

class CustomTextEdit(QTextEdit):
    """
    自定义文本编辑组件，继承自QTextEdit
    
    保留QTextEdit的核心功能，同时提供统一的接口和样式
    便于未来进行组件重构和维护
    """
    
    def __init__(self, parent=None, read_only=False):
        """
        初始化自定义文本编辑组件
        
        Args:
            parent: 父组件
            read_only: 是否为只读模式
        """
        super().__init__(parent)
        
        # 设置默认属性
        self.setReadOnly(read_only)
        self.setLineWrapMode(QTextEdit.WidgetWidth)  # 自动换行
        self.setAcceptRichText(False)  # 只接受纯文本
        
        # 设置默认字体
        font = QFont("Microsoft YaHei", 10)
        self.setFont(font)
        
        # 设置默认样式
        self.setStyleSheet("""
            QTextEdit {
                border: 1px solid #e0e0e0;
                border-radius: 4px;
                padding: 8px;
                background-color: #ffffff;
                color: #333333;
            }
            QTextEdit:focus {
                border: 1px solid #2196f3;
                outline: none;
            }
            QTextEdit:read-only {
                background-color: #f5f5f5;
            }
        """)
    
    def set_plain_text(self, text):
        """
        设置纯文本内容
        
        Args:
            text: 要设置的文本内容
        """
        self.setPlainText(text)
    
    def get_plain_text(self):
        """
        获取纯文本内容
        
        Returns:
            str: 当前文本内容
        """
        return self.toPlainText()
    
    def set_placeholder_text(self, text):
        """
        设置占位文本
        
        Args:
            text: 占位文本内容
        """
        self.setPlaceholderText(text)
    
    def set_read_only(self, read_only):
        """
        设置只读模式
        
        Args:
            read_only: 是否为只读模式
        """
        self.setReadOnly(read_only)
    
    def get_selected_text(self):
        """
        获取选中的文本
        
        Returns:
            str: 选中的文本内容
        """
        return self.textCursor().selectedText()
    
    def get_selection_range(self):
        """
        获取选中的文本范围
        
        Returns:
            tuple: (start, end) 选中范围的起始和结束位置
        """
        cursor = self.textCursor()
        return (cursor.selectionStart(), cursor.selectionEnd())
    
    def set_line_wrap_mode(self, mode):
        """
        设置换行模式
        
        Args:
            mode: 换行模式，如QTextEdit.WidgetWidth
        """
        self.setLineWrapMode(mode)
    
    def set_font(self, font):
        """
        设置字体
        
        Args:
            font: QFont对象
        """
        self.setFont(font)
    
    def set_style_sheet(self, style_sheet):
        """
        设置样式表
        
        Args:
            style_sheet: 样式表字符串
        """
        self.setStyleSheet(style_sheet)

    @classmethod
    def create_read_only_editor(cls, parent=None):
        """
        创建只读编辑器实例
        
        Args:
            parent: 父组件
            
        Returns:
            CustomTextEdit: 只读编辑器实例
        """
        return cls(parent, read_only=True)
    
    @classmethod
    def create_editable_editor(cls, parent=None):
        """
        创建可编辑编辑器实例
        
        Args:
            parent: 父组件
            
        Returns:
            CustomTextEdit: 可编辑编辑器实例
        """
        return cls(parent, read_only=False)