from PyQt5.QtWidgets import QWidget, QVBoxLayout, QStackedWidget, QLabel
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont
from components import PanelTitleBar, FileTree


class DocumentsView(QWidget):
    """
    资源管理器视图类，继承自QWidget
    
    该类提供了一个资源管理器界面，用于显示和管理文件系统。
    包含两个页面：一个提示页面（未打开文件夹时显示）和一个
    内容页面（显示文件树）。
    
    核心特性:
        - 堆叠式页面切换（提示页/内容页）
        - 集成FileTree组件显示文件结构
        - 美观的空白状态提示界面
    """
    
    def __init__(self):
        """
        初始化DocumentsView实例
        
        创建垂直布局、标题栏和堆叠窗口组件，并初始化两个页面。
        默认显示提示页面。
        
        参数:
            无
            
        副作用:
            初始化UI组件，创建提示页和内容页
            
        异常:
            无
        """
        super().__init__()
        main_layout = QVBoxLayout()
        self.setLayout(main_layout)
        
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        title_bar = PanelTitleBar("资源管理器")
        main_layout.addWidget(title_bar)
        
        self.stacked_widget = QStackedWidget()
        main_layout.addWidget(self.stacked_widget)
        
        self.create_placeholder_page()
        
        self.create_content_page()
        
        self.show_placeholder()
    
    def create_placeholder_page(self):
        """
        创建提示页面
        
        创建一个空白状态页面，显示"当前未打开文档"的提示信息。
        使用美观的样式设计。
        
        参数:
            无
            
        返回:
            无
            
        副作用:
            创建并添加占位符页面到堆叠窗口
            
        异常:
            无
        """
        placeholder_widget = QWidget()
        layout = QVBoxLayout()
        placeholder_widget.setLayout(layout)
        
        self.placeholder_label = QLabel("当前未打开文档")
        self.placeholder_label.setAlignment(Qt.AlignCenter)
        
        font = QFont()
        font.setPointSize(12)
        self.placeholder_label.setFont(font)
        
        self.placeholder_label.setStyleSheet("""
            QLabel {
                color: #666666;
                padding: 30px;
                background-color: #f5f7fa;
                border-radius: 8px;
                border: 2px dashed #d0d7e3;
            }
        """)
        
        placeholder_widget.setStyleSheet("""
            QWidget {
                background-color: #f0f2f5;
            }
        """)
        
        layout.addWidget(self.placeholder_label)
        self.stacked_widget.addWidget(placeholder_widget)
    
    def create_content_page(self):
        """
        创建内容页面
        
        创建包含FileTree组件的内容页面，用于显示文件系统结构。
        
        参数:
            无
            
        返回:
            无
            
        副作用:
            创建并添加内容页面到堆叠窗口，初始化file_tree属性
            
        异常:
            无
        """
        content_widget = QWidget()
        layout = QVBoxLayout()
        content_widget.setLayout(layout)
        layout.setContentsMargins(0, 0, 0, 0)
        
        self.file_tree = FileTree()
        layout.addWidget(self.file_tree)
        self.stacked_widget.addWidget(content_widget)
    
    def show_placeholder(self):
        """
        显示提示页面
        
        切换堆叠窗口到提示页面（索引0）。
        
        参数:
            无
            
        返回:
            无
            
        副作用:
            切换堆叠窗口的当前页面
            
        异常:
            无
        """
        self.stacked_widget.setCurrentIndex(0)
    
    def show_content(self):
        """
        显示内容页面
        
        切换堆叠窗口到内容页面（索引1）。
        
        参数:
            无
            
        返回:
            无
            
        副作用:
            切换堆叠窗口的当前页面
            
        异常:
            无
        """
        self.stacked_widget.setCurrentIndex(1)
