from PyQt5.QtWidgets import QWidget, QVBoxLayout, QListWidget, QListWidgetItem, QStackedWidget, QLabel, QMenu
from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5.QtGui import QFont

class BookmarksPanel(QWidget):
    bookmark_clicked = pyqtSignal(dict)
    bookmark_deleted = pyqtSignal(str)
    
    def __init__(self):
        super().__init__()
        main_layout = QVBoxLayout()
        self.setLayout(main_layout)
        
        # 设置布局边距
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        # 创建堆叠窗口
        self.stacked_widget = QStackedWidget()
        main_layout.addWidget(self.stacked_widget)
        
        # 创建提示页面
        self.create_placeholder_page()
        
        # 创建内容页面
        self.create_content_page()
        
        # 默认显示提示页面
        self.show_placeholder()
        
        # 存储书签数据
        self.bookmarks = []
        self.data_manager = None
    
    def create_placeholder_page(self):
        """创建提示页面"""
        placeholder_widget = QWidget()
        layout = QVBoxLayout()
        placeholder_widget.setLayout(layout)
        
        # 创建提示标签
        self.placeholder_label = QLabel("暂未添加书签")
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
        
        # 创建列表控件
        self.list_widget = QListWidget()
        self.list_widget.setStyleSheet("""
            QListWidget {
                border: none;
                background-color: #ffffff;
                outline: none;
            }
            QListWidget::item {
                padding: 10px;
                border-bottom: 1px solid #e0e0e0;
            }
            QListWidget::item:hover {
                background-color: #f5f7fa;
            }
            QListWidget::item:selected {
                background-color: #e3f2fd;
                color: black;
            }
        """)
        
        # 设置右键菜单策略
        self.list_widget.setContextMenuPolicy(Qt.CustomContextMenu)
        self.list_widget.customContextMenuRequested.connect(self._on_context_menu)
        
        layout.addWidget(self.list_widget)
        
        # 连接点击事件
        self.list_widget.itemClicked.connect(self._on_item_clicked)
        
        self.stacked_widget.addWidget(content_widget)
    
    def connect_data_manager(self, data_manager):
        """连接DataManager用于删除书签"""
        self.data_manager = data_manager
    
    def set_bookmarks(self, bookmarks):
        """设置书签列表"""
        self.bookmarks = bookmarks
        self._update_display()
    
    def add_bookmark(self, bookmark):
        """添加单个书签"""
        self.bookmarks.append(bookmark)
        self._update_display()
    
    def clear_bookmarks(self):
        """清除所有书签"""
        self.bookmarks = []
        self._update_display()
    
    def _update_display(self):
        """更新显示"""
        self.list_widget.clear()
        
        if not self.bookmarks:
            self.show_placeholder()
        else:
            self.show_content()
            for bookmark in self.bookmarks:
                # 创建列表项
                item = QListWidgetItem()
                # 设置显示文本
                text = bookmark.get('text', '')
                if not text:
                    text = '(无内容)'
                item.setText(text)
                # 存储书签数据
                item.setData(Qt.UserRole, bookmark)
                self.list_widget.addItem(item)
    
    def _on_item_clicked(self, item):
        """处理列表项点击事件"""
        bookmark = item.data(Qt.UserRole)
        if bookmark:
            self.bookmark_clicked.emit(bookmark)
    
    def _on_context_menu(self, pos):
        """处理右键菜单事件"""
        # 获取点击位置的项目
        item = self.list_widget.itemAt(pos)
        if not item:
            return
        
        bookmark = item.data(Qt.UserRole)
        if not bookmark:
            return
        
        # 创建右键菜单
        menu = QMenu(self)
        
        # 添加菜单项
        jump_action = menu.addAction("跳转到")
        delete_action = menu.addAction("删除")
        
        # 执行菜单
        action = menu.exec_(self.list_widget.mapToGlobal(pos))
        
        if action == jump_action:
            self.bookmark_clicked.emit(bookmark)
        elif action == delete_action:
            self._delete_bookmark(bookmark)
    
    def _delete_bookmark(self, bookmark):
        """删除书签"""
        bookmark_uuid = bookmark.get('bookmark_uuid')
        if not bookmark_uuid:
            return
        
        # 如果有DataManager，使用DataManager删除
        if self.data_manager:
            self.data_manager.remove_bookmark(bookmark_uuid)
        else:
            # 否则直接从本地列表删除
            for i, b in enumerate(self.bookmarks):
                if b.get('bookmark_uuid') == bookmark_uuid:
                    self.bookmarks.pop(i)
                    self._update_display()
                    self.bookmark_deleted.emit(bookmark_uuid)
                    break
    
    def show_placeholder(self):
        """显示提示页面"""
        self.stacked_widget.setCurrentIndex(0)
    
    def show_content(self):
        """显示内容页面"""
        self.stacked_widget.setCurrentIndex(1)
