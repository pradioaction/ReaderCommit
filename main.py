import sys
import os
from PyQt5.QtWidgets import QApplication, QMainWindow, QWidget, QHBoxLayout, QSplitter, QVBoxLayout, QMessageBox
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QKeySequence

from view import DocumentsView, LibrariesView, TextView
from components import AppTitleBar
from BookItem import DataManager
from services import TranslationService


class MainWindow(QMainWindow):
    """
    应用程序主窗口类，继承自QMainWindow
    
    该类是QSDReader应用程序的主界面，负责组织和协调所有UI组件，
    包括标题栏、资源管理器、库视图和文本编辑器。采用VSCode风格的
    分割式布局，并支持自定义窗口边框和大小调整。
    
    核心特性:
        - 自定义无边框窗口，带标题栏和窗口控制按钮
        - VSCode风格的三面板布局（左侧资源管理器/库，右侧编辑器）
        - 可拖动调整大小的分割器
        - 完整的窗口操作（移动、最小化、最大化、关闭）
        - 集成DataManager进行数据管理
    """
    
    def __init__(self):
        """
        初始化MainWindow实例
        
        创建主窗口界面，设置窗口属性，初始化所有UI组件，
        建立信号连接，并设置初始布局。
        
        参数:
            无
            
        副作用:
            初始化主窗口、创建所有UI组件、建立信号连接
            
        异常:
            无
        """
        super().__init__()
        self.setWindowTitle('PyQt应用 - VSCode布局')
        self.setGeometry(100, 100, 800, 600)
        self.setWindowFlags(Qt.Window | Qt.FramelessWindowHint)
        self.setStyleSheet("QMainWindow { border: 1px solid #ccc; }")
        
        self.data_manager = DataManager(self)
        
        # 初始化翻译服务
        self.translation_service = TranslationService()
        print("[DEBUG] 翻译服务初始化完成")
        
        # 初始化设置管理器
        from settingmanager import SettingsManager
        self.settings_manager = SettingsManager()
        
        central_widget = QWidget(self)
        self.setCentralWidget(central_widget)
        
        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        central_widget.setLayout(main_layout)
        
        self.title_bar = AppTitleBar(self)
        main_layout.addWidget(self.title_bar)
        
        self.title_bar.save_triggered.connect(self.on_save)
        self.title_bar.open_file_triggered.connect(self.on_open_file)
        self.title_bar.open_folder_triggered.connect(self.on_open_folder)
        self.title_bar.settings_triggered.connect(self.on_settings)
        self.title_bar.recent_file_clicked.connect(self.on_recent_file_clicked)
        
        self.title_bar.minimize_button.clicked.connect(self.showMinimized)
        self.title_bar.maximize_button.clicked.connect(self.toggleMaximized)
        self.title_bar.close_button.clicked.connect(self.close)
        
        left_splitter = QSplitter(Qt.Vertical)
        self.documents_view = DocumentsView()
        self.libraries_view = LibrariesView()
        left_splitter.addWidget(self.documents_view)
        left_splitter.addWidget(self.libraries_view)
        left_splitter.setSizes([150, 300])
        
        self.documents_view.file_tree.file_double_clicked.connect(self.on_file_double_clicked)
        self.documents_view.file_tree.folder_loaded.connect(self.on_folder_loaded)
        
        self.data_manager.data_loaded.connect(self.on_data_loaded)
        self.data_manager.data_saved.connect(self.on_data_saved)
        self.data_manager.error_occurred.connect(self.on_error_occurred)
        self.data_manager.all_files_closed.connect(self.on_all_files_closed)
        
        self.text_view = TextView(use_tabs=True)
        self.text_view.connect_data_manager(self.data_manager)
        
        # 连接LibrariesView到DataManager和TextView
        self.libraries_view.connect_data_manager(self.data_manager)
        self.libraries_view.connect_text_view(self.text_view)
        
        main_splitter = QSplitter(Qt.Horizontal)
        main_splitter.addWidget(left_splitter)
        main_splitter.addWidget(self.text_view)
        main_splitter.setSizes([200, 400])
        
        main_layout.addWidget(main_splitter)
        
        # 恢复文件状态（在所有组件初始化完成后）
        self._restore_file_state()
    
    def toggleMaximized(self):
        """
        切换窗口最大化状态
        
        在正常状态和最大化状态之间切换窗口显示。
        
        参数:
            无
            
        返回:
            无
            
        副作用:
            切换窗口的最大化/正常状态
            
        异常:
            无
        """
        if self.isMaximized():
            self.showNormal()
        else:
            self.showMaximized()
    
    def mousePressEvent(self, event):
        """
        处理鼠标按下事件
        
        当鼠标左键按下时，检查是否在窗口边缘，若是则记录位置以便后续调整窗口大小。
        
        参数:
            event (QMouseEvent): 鼠标事件对象
            
        返回:
            无
            
        副作用:
            可能设置edge和drag_start_pos属性，改变光标样式
            
        异常:
            无（异常被捕获并打印）
        """
        try:
            if event.button() == Qt.LeftButton:
                self.edge = self.getEdgeAtPosition(event.pos())
                if self.edge != '':
                    self.drag_start_pos = event.pos()
                    self.setCursor(Qt.SizeAllCursor)
        except Exception as e:
            print(f"鼠标按下事件错误: {e}")
    
    def mouseMoveEvent(self, event):
        """
        处理鼠标移动事件
        
        当鼠标移动时，检查是否在窗口边缘以改变光标样式；
        如果正在拖动边缘，则调整窗口大小。
        
        参数:
            event (QMouseEvent): 鼠标事件对象
            
        返回:
            无
            
        副作用:
            可能改变光标样式，可能调整窗口大小
            
        异常:
            无（异常被捕获并打印）
        """
        try:
            edge = self.getEdgeAtPosition(event.pos())
            if edge != '':
                if edge == 'left' or edge == 'right':
                    self.setCursor(Qt.SizeHorCursor)
                elif edge == 'top' or edge == 'bottom':
                    self.setCursor(Qt.SizeVerCursor)
                elif edge == 'top-left' or edge == 'bottom-right':
                    self.setCursor(Qt.SizeFDiagCursor)
                elif edge == 'top-right' or edge == 'bottom-left':
                    self.setCursor(Qt.SizeBDiagCursor)
            else:
                self.setCursor(Qt.ArrowCursor)
            
            if hasattr(self, 'edge') and self.edge != '' and event.buttons() & Qt.LeftButton:
                if hasattr(self, 'drag_start_pos'):
                    self.resizeWindow(event.pos())
        except Exception as e:
            print(f"鼠标移动事件错误: {e}")
    
    def mouseReleaseEvent(self, event):
        """
        处理鼠标释放事件
        
        当鼠标释放时，重置边缘状态并恢复默认光标样式。
        
        参数:
            event (QMouseEvent): 鼠标事件对象
            
        返回:
            无
            
        副作用:
            重置edge属性，恢复默认光标样式
            
        异常:
            无（异常被捕获并打印）
        """
        try:
            self.edge = ''
            self.setCursor(Qt.ArrowCursor)
        except Exception as e:
            print(f"鼠标释放事件错误: {e}")
    
    def getEdgeAtPosition(self, pos):
        """
        获取鼠标位置对应的窗口边缘
        
        判断鼠标当前位置在窗口的哪个边缘或角落，用于窗口大小调整。
        
        参数:
            pos (QPoint): 鼠标位置（相对于窗口）
            
        返回:
            str: 边缘标识字符串，如'left'、'top-right'等，非边缘返回空字符串
            
        副作用:
            无
            
        异常:
            无
        """
        margin = 10
        x, y = pos.x(), pos.y()
        width, height = self.width(), self.height()
        
        if x < margin and y < margin:
            return 'top-left'
        elif x >= width - margin and y < margin:
            return 'top-right'
        elif x < margin and y >= height - margin:
            return 'bottom-left'
        elif x >= width - margin and y >= height - margin:
            return 'bottom-right'
        elif x < margin:
            return 'left'
        elif x >= width - margin:
            return 'right'
        elif y < margin:
            return 'top'
        elif y >= height - margin:
            return 'bottom'
        else:
            return ''
    
    def resizeWindow(self, pos):
        """
        调整窗口大小
        
        根据当前拖动的边缘和鼠标移动距离调整窗口的大小和位置。
        
        参数:
            pos (QPoint): 当前鼠标位置
            
        返回:
            无
            
        副作用:
            调整窗口的几何属性（位置和大小）
            
        异常:
            无（异常被捕获并打印）
        """
        try:
            delta_x = pos.x() - self.drag_start_pos.x()
            delta_y = pos.y() - self.drag_start_pos.y()
            
            geometry = self.geometry()
            x, y, width, height = geometry.x(), geometry.y(), geometry.width(), geometry.height()
            
            new_x, new_y, new_width, new_height = x, y, width, height
            
            if self.edge == 'left':
                new_width = max(100, width - delta_x)
                new_x = x + delta_x
            elif self.edge == 'right':
                new_width = max(100, width + delta_x)
            elif self.edge == 'top':
                new_height = max(100, height - delta_y)
                new_y = y + delta_y
            elif self.edge == 'bottom':
                new_height = max(100, height + delta_y)
            elif self.edge == 'top-left':
                new_width = max(100, width - delta_x)
                new_height = max(100, height - delta_y)
                new_x = x + delta_x
                new_y = y + delta_y
            elif self.edge == 'top-right':
                new_width = max(100, width + delta_x)
                new_height = max(100, height - delta_y)
                new_y = y + delta_y
            elif self.edge == 'bottom-left':
                new_width = max(100, width - delta_x)
                new_height = max(100, height + delta_y)
                new_x = x + delta_x
            elif self.edge == 'bottom-right':
                new_width = max(100, width + delta_x)
                new_height = max(100, height + delta_y)
            
            if self.edge in ['left', 'right', 'top-left', 'top-right', 'bottom-left', 'bottom-right']:
                self.setGeometry(new_x, new_y, new_width, new_height)
            elif self.edge in ['top', 'bottom']:
                self.setGeometry(new_x, new_y, new_width, new_height)
            
            self.drag_start_pos = pos
        except Exception as e:
            print(f"调整窗口大小错误: {e}")
    
    def on_save(self):
        """
        处理保存事件
        
        当用户点击保存按钮或菜单项时，调用DataManager保存当前数据。
        
        参数:
            无
            
        返回:
            无
            
        副作用:
            可能保存数据
            
        异常:
            无（异常被捕获并打印）
        """
        try:
            self.data_manager.save_current_data()
        except Exception as e:
            print(f"保存错误: {e}")
    
    def on_open_file(self):
        """
        处理打开文件事件
        
        当用户点击打开文件菜单项时，处理打开文件的逻辑（当前为占位实现）。
        
        参数:
            无
            
        返回:
            无
            
        副作用:
            无（待实现）
            
        异常:
            无（异常被捕获并打印）
        """
        try:
            print("打开文件...")
        except Exception as e:
            print(f"打开文件错误: {e}")
    
    def on_open_folder(self):
        """
        处理打开文件夹事件
        
        当用户点击打开文件夹菜单项时，调用文件树组件的文件夹对话框。
        
        参数:
            无
            
        返回:
            无
            
        副作用:
            可能显示文件夹选择对话框
            
        异常:
            无（异常被捕获并打印）
        """
        try:
            self.documents_view.file_tree.open_folder_dialog()
        except Exception as e:
            print(f"打开文件夹错误: {e}")
    
    def on_file_double_clicked(self, file_path):
        """
        处理文件双击事件
        
        当用户在文件树中双击文件时，加载该文件并显示在编辑器中。
        
        参数:
            file_path (str): 被双击的文件路径
            
        返回:
            无
            
        副作用:
            加载文件，更新编辑器，显示库视图内容
            
        异常:
            无（异常被捕获并打印）
        """
        try:
            print(f"加载文件: {file_path}")
            success = self.data_manager.load_text_file(file_path)
            if success:
                self.libraries_view.show_content()
                # 更新文件状态
                self._update_file_state(file_path)
        except Exception as e:
            print(f"加载文件错误: {e}")
    
    def on_folder_loaded(self, folder_path):
        """
        处理文件夹加载完成事件
        
        当文件树成功加载文件夹时，更新资源管理器视图以显示内容。
        
        参数:
            folder_path (str): 已加载的文件夹路径
            
        返回:
            无
            
        副作用:
            显示资源管理器的内容页面
            
        异常:
            无（异常被捕获并打印）
        """
        try:
            print(f"文件夹已加载: {folder_path}")
            self.documents_view.show_content()
            # 更新上次打开的文件夹路径
            self.settings_manager.set('general.last_folder', folder_path)
            self.settings_manager.save_config()
        except Exception as e:
            print(f"文件夹加载事件处理错误: {e}")
    
    def on_data_loaded(self, file_path):
        """
        处理数据加载完成事件
        
        当DataManager成功加载文件数据时，更新窗口标题。
        
        参数:
            file_path (str): 已加载的文件路径
            
        返回:
            无
            
        副作用:
            更新窗口标题
            
        异常:
            无
        """
        print(f"数据已加载: {file_path}")
        self.setWindowTitle(f'PyQt应用 - VSCode布局 - {os.path.basename(file_path)}')
    
    def on_data_saved(self, file_path):
        """
        处理数据保存完成事件
        
        当DataManager成功保存数据时，打印日志信息。
        
        参数:
            file_path (str): 已保存的文件路径
            
        返回:
            无
            
        副作用:
            打印日志信息
            
        异常:
            无
        """
        print(f"数据已保存: {file_path}")
    
    def on_error_occurred(self, error_msg):
        """
        处理错误事件
        
        当DataManager发生错误时，显示警告消息框并打印错误日志。
        
        参数:
            error_msg (str): 错误消息
            
        返回:
            无
            
        副作用:
            显示警告消息框，打印错误日志
            
        异常:
            无
        """
        QMessageBox.warning(self, "错误", error_msg)
        print(f"错误: {error_msg}")
    
    def on_all_files_closed(self):
        """
        处理所有文件关闭事件
        
        当所有文件都关闭时，重置窗口标题到默认状态。
        
        参数:
            无
            
        返回:
            无
            
        副作用:
            重置窗口标题
            
        异常:
            无
        """
        print("所有文件已关闭，重置界面")
        self.setWindowTitle('PyQt应用 - VSCode布局')
    
    def _restore_file_state(self):
        """
        恢复文件状态
        
        从配置中读取上次打开的文件夹和文件路径，并尝试恢复状态。
        
        参数:
            无
            
        返回:
            无
            
        副作用:
            可能加载上次打开的文件夹和文件
            
        异常:
            无
        """
        try:
            # 读取上次打开的文件夹路径
            last_folder = self.settings_manager.get('general.last_folder')
            if last_folder and os.path.exists(last_folder):
                print(f"[DEBUG] 恢复上次打开的文件夹: {last_folder}")
                # 加载文件夹
                self.documents_view.file_tree.load_folder(last_folder)
            
            # 读取上次打开的文件路径
            last_opened_file = self.settings_manager.get('general.last_opened_file')
            if last_opened_file and os.path.exists(last_opened_file):
                print(f"[DEBUG] 恢复上次打开的文件: {last_opened_file}")
                # 加载文件
                success = self.data_manager.load_text_file(last_opened_file)
                if success:
                    self.libraries_view.show_content()
        except Exception as e:
            print(f"[DEBUG] 恢复文件状态失败: {e}")
    
    def _update_file_state(self, file_path):
        """
        更新文件状态
        
        更新最近打开的文件列表和上次打开的文件路径。
        
        参数:
            file_path (str): 已打开的文件路径
            
        返回:
            无
            
        副作用:
            更新配置文件中的文件状态信息
            
        异常:
            无
        """
        try:
            # 更新最近打开的文件列表
            recent_files = self.settings_manager.get('general.recent_files')
            if not isinstance(recent_files, list):
                recent_files = []
            
            # 移除重复的文件路径
            if file_path in recent_files:
                recent_files.remove(file_path)
            
            # 将当前文件路径添加到列表开头
            recent_files.insert(0, file_path)
            
            # 限制最近文件列表的长度（最多10个）
            recent_files = recent_files[:10]
            
            # 更新配置
            self.settings_manager.set('general.recent_files', recent_files)
            
            # 更新上次打开的文件路径
            self.settings_manager.set('general.last_opened_file', file_path)
            
            # 更新上次打开的文件夹路径
            folder_path = os.path.dirname(file_path)
            if os.path.exists(folder_path):
                self.settings_manager.set('general.last_folder', folder_path)
            
            # 保存配置
            self.settings_manager.save_config()
            
            print(f"[DEBUG] 更新文件状态: {file_path}")
        except Exception as e:
            print(f"[DEBUG] 更新文件状态失败: {e}")
    
    def on_recent_file_clicked(self, file_path):
        """
        处理最近文件点击事件
        
        当用户点击最近文件菜单中的文件时，打开该文件。
        
        参数:
            file_path (str): 被点击的文件路径
            
        返回:
            无
            
        副作用:
            加载文件，更新编辑器，显示库视图内容
            
        异常:
            无（异常被捕获并打印）
        """
        try:
            print(f"打开最近文件: {file_path}")
            # 加载文件
            success = self.data_manager.load_text_file(file_path)
            if success:
                self.libraries_view.show_content()
                # 更新文件状态
                self._update_file_state(file_path)
        except Exception as e:
            print(f"打开最近文件错误: {e}")
    
    def on_settings(self):
        """
        处理设置菜单点击事件
        
        当用户点击设置菜单项时，显示独立的设置对话框。
        
        参数:
            无
            
        返回:
            无
            
        副作用:
            显示设置对话框
            
        异常:
            无
        """
        try:
            from components import SettingsWindow
            settings_dialog = SettingsWindow(self)
            settings_dialog.exec_()
        except Exception as e:
            print(f"显示设置窗口错误: {e}")


if __name__ == '__main__':
    """
    应用程序入口点
    
    创建QApplication实例，初始化主窗口并显示，进入事件循环。
    
    参数:
        无（使用命令行参数）
        
    返回:
        无
        
    副作用:
        创建并显示应用程序窗口，进入Qt事件循环
        
    异常:
        无
    """
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec_())
