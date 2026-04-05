from PyQt5.QtWidgets import QWidget, QHBoxLayout, QPushButton, QLabel, QMainWindow, QMenu, QAction
from PyQt5.QtCore import Qt, QSize, pyqtSignal
from PyQt5.QtGui import QIcon, QPalette, QColor
import os
from settingmanager import SettingsManager


class AppTitleBar(QWidget):
    # 定义信号
    save_triggered = pyqtSignal()
    open_file_triggered = pyqtSignal()
    open_folder_triggered = pyqtSignal()
    settings_triggered = pyqtSignal()
    recent_file_clicked = pyqtSignal(str)  # 最近文件点击信号
    
    def __init__(self, parent=None):
        super().__init__(parent)
        layout = QHBoxLayout()
        self.setLayout(layout)
        
        # 设置固定高度，与系统标题栏一致
        self.setFixedHeight(32)
        
        # 设置背景颜色，比窗口内部更深
        palette = self.palette()
        palette.setColor(QPalette.Window, QColor(224, 224, 224))  # #e0e0e0
        self.setPalette(palette)
        self.setAutoFillBackground(True)
        
        # 设置布局边距和间距
        layout.setContentsMargins(8, 4, 8, 4)
        layout.setSpacing(6)
        
        # 应用图标
        icon_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'logo.png')
        self.icon_label = QLabel()
        if os.path.exists(icon_path):
            self.icon_label.setPixmap(QIcon(icon_path).pixmap(QSize(24, 24)))
        self.icon_label.setFixedSize(24, 24)
        layout.addWidget(self.icon_label)
        
        # 创建"打开"下拉菜单
        self.open_menu_button = QPushButton("打开")
        self.open_menu_button.setFixedSize(60, 24)
        self.open_menu_button.setStyleSheet("""
            QPushButton {
                font-size: 12px;
                border: none;
                border-radius: 4px;
                background-color: transparent;
            }
            QPushButton:hover {
                background-color: #d0d0d0;
            }
        """)
        self.open_menu = QMenu(self)
        self.open_file_action = QAction("打开文件...", self)
        self.open_file_action.setShortcut("Ctrl+O")
        self.open_folder_action = QAction("打开文件夹...", self)
        self.open_folder_action.setShortcut("Ctrl+K Ctrl+O")
        
        # 创建最近打开子菜单
        self.open_recent_action = QAction("最近打开", self)
        self.recent_files_menu = QMenu("最近打开", self)
        self.open_recent_action.setMenu(self.recent_files_menu)
        
        self.open_menu.addAction(self.open_file_action)
        self.open_menu.addAction(self.open_folder_action)
        self.open_menu.addSeparator()
        self.open_menu.addAction(self.open_recent_action)
        self.open_menu_button.setMenu(self.open_menu)
        
        # 初始化设置管理器
        self.settings_manager = SettingsManager()
        # 更新最近文件菜单
        self.update_recent_files_menu()
        layout.addWidget(self.open_menu_button)
        
        # 创建"编辑"下拉菜单
        self.edit_menu_button = QPushButton("编辑")
        self.edit_menu_button.setFixedSize(60, 24)
        self.edit_menu_button.setStyleSheet("""
            QPushButton {
                font-size: 12px;
                border: none;
                border-radius: 4px;
                background-color: transparent;
            }
            QPushButton:hover {
                background-color: #d0d0d0;
            }
        """)
        self.edit_menu = QMenu(self)
        self.save_action = QAction("保存", self)
        self.save_action.setShortcut("Ctrl+S")
        self.undo_action = QAction("撤销", self)
        self.undo_action.setShortcut("Ctrl+Z")
        self.redo_action = QAction("重做", self)
        self.redo_action.setShortcut("Ctrl+Y")
        self.cut_action = QAction("剪切", self)
        self.cut_action.setShortcut("Ctrl+X")
        self.copy_action = QAction("复制", self)
        self.copy_action.setShortcut("Ctrl+C")
        self.paste_action = QAction("粘贴", self)
        self.paste_action.setShortcut("Ctrl+V")
        self.edit_menu.addAction(self.save_action)
        self.edit_menu.addSeparator()
        self.edit_menu.addAction(self.undo_action)
        self.edit_menu.addAction(self.redo_action)
        self.edit_menu.addSeparator()
        self.edit_menu.addAction(self.cut_action)
        self.edit_menu.addAction(self.copy_action)
        self.edit_menu.addAction(self.paste_action)
        self.edit_menu.addSeparator()
        self.settings_action = QAction("设置", self)
        self.edit_menu.addAction(self.settings_action)
        self.edit_menu_button.setMenu(self.edit_menu)
        layout.addWidget(self.edit_menu_button)
        
        # 连接菜单点击事件
        try:
            self.open_file_action.triggered.connect(self.on_open_file)
            self.open_folder_action.triggered.connect(self.on_open_folder)
            self.open_recent_action.triggered.connect(self.on_open_recent)
            self.save_action.triggered.connect(self.on_save)
            self.undo_action.triggered.connect(self.on_undo)
            self.redo_action.triggered.connect(self.on_redo)
            self.cut_action.triggered.connect(self.on_cut)
            self.copy_action.triggered.connect(self.on_copy)
            self.paste_action.triggered.connect(self.on_paste)
            self.settings_action.triggered.connect(self.on_settings)
        except Exception as e:
            print(f"连接菜单事件错误: {e}")
        
        # 占位符，用于将按钮推到右侧
        layout.addStretch()
        
        # 最小化按钮
        self.minimize_button = QPushButton("_")
        self.minimize_button.setFixedSize(24, 24)
        self.minimize_button.setStyleSheet("""
            QPushButton {
                font-size: 12px;
                font-weight: bold;
                border: none;
                border-radius: 4px;
                background-color: #f0f0f0;
            }
            QPushButton:hover {
                background-color: #e0e0e0;
            }
        """)
        layout.addWidget(self.minimize_button)
        
        # 最大化按钮
        self.maximize_button = QPushButton("□")
        self.maximize_button.setFixedSize(24, 24)
        self.maximize_button.setStyleSheet("""
            QPushButton {
                font-size: 10px;
                font-weight: bold;
                border: none;
                border-radius: 4px;
                background-color: #f0f0f0;
            }
            QPushButton:hover {
                background-color: #e0e0e0;
            }
        """)
        layout.addWidget(self.maximize_button)
        
        # 关闭按钮
        self.close_button = QPushButton("X")
        self.close_button.setFixedSize(24, 24)
        self.close_button.setStyleSheet("""
            QPushButton {
                font-size: 10px;
                font-weight: bold;
                border: none;
                border-radius: 4px;
                background-color: #ff5f56;
                color: white;
            }
            QPushButton:hover {
                background-color: #ff3b30;
            }
        """)
        layout.addWidget(self.close_button)
    
    def mousePressEvent(self, event):
        """处理鼠标按下事件，用于窗口移动"""
        if event.button() == Qt.LeftButton:
            # 检查是否在窗口边缘
            if not self.is_at_window_edge(event.pos()):
                # 记录鼠标按下的位置
                self.drag_start_pos = event.globalPos()
                # 获取主窗口对象
                self.window = self.parent()
                # 确保获取的是主窗口，而不是内部窗口
                while self.window and not isinstance(self.window, QMainWindow):
                    self.window = self.window.parent()
            else:
                # 在窗口边缘，让主窗口处理
                event.ignore()
    
    def mouseMoveEvent(self, event):
        """处理鼠标移动事件，用于窗口移动"""
        if event.buttons() & Qt.LeftButton and hasattr(self, 'drag_start_pos') and hasattr(self, 'window') and self.window:
            # 检查是否在窗口边缘
            if not self.is_at_window_edge(event.pos()):
                # 计算鼠标移动的距离
                delta = event.globalPos() - self.drag_start_pos
                # 移动主窗口
                self.window.move(self.window.x() + delta.x(), self.window.y() + delta.y())
                # 更新鼠标按下的位置
                self.drag_start_pos = event.globalPos()
            else:
                # 在窗口边缘，让主窗口处理
                event.ignore()
    
    def is_at_window_edge(self, pos):
        """检查鼠标位置是否在窗口边缘"""
        margin = 10  # 边缘检测的宽度
        # 获取主窗口对象
        window = self.parent()
        while window and not isinstance(window, QMainWindow):
            window = window.parent()
        
        if window:
            # 转换为相对于主窗口的坐标
            global_pos = self.mapToGlobal(pos)
            window_pos = window.mapFromGlobal(global_pos)
            x, y = window_pos.x(), window_pos.y()
            width, height = window.width(), window.height()
            
            # 检查是否在窗口边缘
            if (x < margin or x >= width - margin or 
                y < margin or y >= height - margin):
                return True
        return False
    
    def mouseDoubleClickEvent(self, event):
        """处理鼠标双击事件，用于窗口最大化/恢复"""
        if event.button() == Qt.LeftButton:
            # 获取主窗口对象
            window = self.parent()
            # 确保获取的是主窗口，而不是内部窗口
            while window and not isinstance(window, QMainWindow):
                window = window.parent()
            if window:
                if window.isMaximized():
                    window.showNormal()
                else:
                    window.showMaximized()
    
    def sizeHint(self):
        # 返回固定高度，与系统标题栏一致
        return QSize(self.width(), 32)
    
    def on_open_file(self):
        """处理打开文件菜单点击事件"""
        try:
            print("打开文件...")
            self.open_file_triggered.emit()
        except Exception as e:
            print(f"打开文件错误: {e}")
    
    def on_open_folder(self):
        """处理打开文件夹菜单点击事件"""
        try:
            print("打开文件夹...")
            self.open_folder_triggered.emit()
        except Exception as e:
            print(f"打开文件夹错误: {e}")
    
    def on_save(self):
        """处理保存菜单点击事件"""
        try:
            print("保存...")
            self.save_triggered.emit()
        except Exception as e:
            print(f"保存错误: {e}")
    
    def update_recent_files_menu(self):
        """更新最近文件菜单"""
        try:
            # 清空现有的菜单项
            self.recent_files_menu.clear()
            
            # 从配置中获取最近文件列表
            recent_files = self.settings_manager.get('general.recent_files')
            if isinstance(recent_files, list) and len(recent_files) > 0:
                # 最多显示10个最近文件
                recent_files = recent_files[:10]
                
                # 添加最近文件到菜单
                for i, file_path in enumerate(recent_files):
                    # 只显示文件名，不显示完整路径
                    file_name = os.path.basename(file_path)
                    # 添加菜单项，使用数字作为快捷键
                    action = QAction(f"&{i+1}. {file_name}", self)
                    # 存储完整路径
                    action.setData(file_path)
                    # 连接点击事件
                    action.triggered.connect(lambda checked, path=file_path: self.on_recent_file_clicked(path))
                    self.recent_files_menu.addAction(action)
                
                # 添加分隔线和清除最近文件选项
                self.recent_files_menu.addSeparator()
                clear_action = QAction("清除最近文件", self)
                clear_action.triggered.connect(self.on_clear_recent_files)
                self.recent_files_menu.addAction(clear_action)
            else:
                # 如果没有最近文件，添加一个禁用的菜单项
                no_files_action = QAction("无最近文件", self)
                no_files_action.setEnabled(False)
                self.recent_files_menu.addAction(no_files_action)
        except Exception as e:
            print(f"更新最近文件菜单错误: {e}")
    
    def on_open_recent(self):
        """处理最近打开菜单点击事件"""
        try:
            # 更新最近文件菜单
            self.update_recent_files_menu()
        except Exception as e:
            print(f"最近打开错误: {e}")
    
    def on_recent_file_clicked(self, file_path):
        """处理最近文件点击事件"""
        try:
            print(f"打开最近文件: {file_path}")
            # 检查文件是否存在
            if os.path.exists(file_path):
                # 发送信号给主窗口
                self.recent_file_clicked.emit(file_path)
            else:
                print(f"文件不存在: {file_path}")
                # 从最近文件列表中移除不存在的文件
                self._remove_nonexistent_file(file_path)
        except Exception as e:
            print(f"打开最近文件错误: {e}")
    
    def on_clear_recent_files(self):
        """清除最近文件列表"""
        try:
            print("清除最近文件列表")
            # 更新配置
            self.settings_manager.set('general.recent_files', [])
            self.settings_manager.save_config()
            # 更新菜单
            self.update_recent_files_menu()
        except Exception as e:
            print(f"清除最近文件错误: {e}")
    
    def _remove_nonexistent_file(self, file_path):
        """从最近文件列表中移除不存在的文件"""
        try:
            recent_files = self.settings_manager.get('general.recent_files')
            if isinstance(recent_files, list) and file_path in recent_files:
                recent_files.remove(file_path)
                self.settings_manager.set('general.recent_files', recent_files)
                self.settings_manager.save_config()
                # 更新菜单
                self.update_recent_files_menu()
        except Exception as e:
            print(f"移除不存在文件错误: {e}")
    
    def on_undo(self):
        """处理撤销菜单点击事件"""
        try:
            print("撤销")
            # 这里可以添加撤销操作的逻辑
        except Exception as e:
            print(f"撤销错误: {e}")
    
    def on_redo(self):
        """处理重做菜单点击事件"""
        try:
            print("重做")
            # 这里可以添加重做操作的逻辑
        except Exception as e:
            print(f"重做错误: {e}")
    
    def on_cut(self):
        """处理剪切菜单点击事件"""
        try:
            print("剪切")
            # 这里可以添加剪切操作的逻辑
        except Exception as e:
            print(f"剪切错误: {e}")
    
    def on_copy(self):
        """处理复制菜单点击事件"""
        try:
            print("复制")
            # 这里可以添加复制操作的逻辑
        except Exception as e:
            print(f"复制错误: {e}")
    
    def on_paste(self):
        """处理粘贴菜单点击事件"""
        try:
            print("粘贴")
            # 这里可以添加粘贴操作的逻辑
        except Exception as e:
            print(f"粘贴错误: {e}")
    
    def on_settings(self):
        """处理设置菜单点击事件"""
        try:
            print("设置")
            self.settings_triggered.emit()
        except Exception as e:
            print(f"设置错误: {e}")
