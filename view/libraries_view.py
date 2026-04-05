from PyQt5.QtWidgets import QWidget, QVBoxLayout, QStackedWidget, QLabel
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont
from components import PanelTitleBar, BookmarksPanel

class LibrariesView(QWidget):
    def __init__(self):
        super().__init__()
        main_layout = QVBoxLayout()
        self.setLayout(main_layout)
        
        # 设置布局边距
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        # 添加标题栏
        title_bar = PanelTitleBar("书签")
        main_layout.addWidget(title_bar)
        
        # 创建堆叠窗口
        self.stacked_widget = QStackedWidget()
        main_layout.addWidget(self.stacked_widget)
        
        # 创建提示页面
        self.create_placeholder_page()
        
        # 创建内容页面
        self.create_content_page()
        
        # 默认显示提示页面
        self.show_placeholder()
        
        # 存储引用
        self.data_manager = None
        self.text_view = None
    
    def create_placeholder_page(self):
        """创建提示页面"""
        placeholder_widget = QWidget()
        layout = QVBoxLayout()
        placeholder_widget.setLayout(layout)
        
        # 创建提示标签
        self.placeholder_label = QLabel("当前未打开文档")
        self.placeholder_label.setAlignment(Qt.AlignCenter)
        
        # 设置字体
        font = QFont()
        font.setPointSize(12)
        self.placeholder_label.setFont(font)
        
        # 设置样式 - 优化的空白界面配色
        self.placeholder_label.setStyleSheet("""
            QLabel {
                color: #666666;
                padding: 30px;
                background-color: #f5f7fa;
                border-radius: 8px;
                border: 2px dashed #d0d7e3;
            }
        """)
        
        # 设置placeholder_widget的背景色
        placeholder_widget.setStyleSheet("""
            QWidget {
                background-color: #f0f2f5;
            }
        """)
        
        layout.addWidget(self.placeholder_label)
        self.stacked_widget.addWidget(placeholder_widget)
    
    def create_content_page(self):
        """创建内容页面"""
        content_widget = QWidget()
        layout = QVBoxLayout()
        content_widget.setLayout(layout)
        layout.setContentsMargins(0, 0, 0, 0)
        
        # 添加书签面板
        self.libraries_panel = BookmarksPanel()
        layout.addWidget(self.libraries_panel)
        self.stacked_widget.addWidget(content_widget)
    
    def connect_data_manager(self, data_manager):
        """连接DataManager"""
        self.data_manager = data_manager
        
        # 连接书签面板到DataManager
        self.libraries_panel.connect_data_manager(data_manager)
        
        # 连接信号
        data_manager.data_loaded.connect(self._on_data_loaded)
        data_manager.bookmarks_updated.connect(self._on_bookmarks_updated)
        data_manager.file_switched.connect(self._on_file_switched)
        data_manager.all_files_closed.connect(self._on_all_files_closed)
        
        # 连接书签面板的点击信号
        self.libraries_panel.bookmark_clicked.connect(self._on_bookmark_clicked)
        
        # 初始更新
        self._update_bookmarks()
    
    def _on_all_files_closed(self):
        """所有文件关闭时的槽函数"""
        self.libraries_panel.clear_bookmarks()
        self.show_placeholder()
    
    def connect_text_view(self, text_view):
        """连接TextView用于跳转书签"""
        self.text_view = text_view
    
    def _on_data_loaded(self, file_path):
        """数据加载时的槽函数"""
        self._update_bookmarks()
    
    def _on_bookmarks_updated(self, file_path):
        """书签更新时的槽函数"""
        if self.data_manager and file_path == self.data_manager.get_current_file_path():
            self._update_bookmarks()
    
    def _on_file_switched(self, old_path, new_path):
        """文件切换时的槽函数"""
        self._update_bookmarks()
    
    def _on_bookmark_clicked(self, bookmark):
        """书签点击时的槽函数"""
        if self.text_view:
            self.text_view.jump_to_bookmark(bookmark)
    
    def _update_bookmarks(self):
        """更新书签显示"""
        if not self.data_manager:
            self.show_placeholder()
            return
        
        book_model = self.data_manager.get_current_book_model()
        if not book_model:
            self.show_placeholder()
            return
        
        bookmarks = self.data_manager.get_bookmarks()
        if bookmarks:
            self.libraries_panel.set_bookmarks(bookmarks)
            self.show_content()
        else:
            self.libraries_panel.clear_bookmarks()
            self.show_placeholder()
    
    def show_placeholder(self):
        """显示提示页面"""
        self.stacked_widget.setCurrentIndex(0)
    
    def show_content(self):
        """显示内容页面"""
        self.stacked_widget.setCurrentIndex(1)
