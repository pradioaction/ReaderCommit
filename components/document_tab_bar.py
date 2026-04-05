from PyQt5.QtWidgets import QTabBar, QWidget
from PyQt5.QtCore import pyqtSignal, Qt
import os


def normalize_path(path):
    """
    规范化文件路径，确保路径分隔符统一，并且消除相对路径部分
    """
    if path:
        path = os.path.normpath(path)
        path = os.path.abspath(path)
    return path


class DocumentTabBar(QTabBar):
    """
    文档标签栏组件，继承自QTabBar
    
    负责显示和管理文档标签，支持添加、移除、切换标签，
    支持标签拖放重排，并通过Qt信号与外部组件通信。
    
    核心特性:
        - 显示文档标签，标签标题为文件名
        - 支持标签关闭按钮
        - 支持标签拖放重排（使用QTabBar原生功能）
        - 拖动时的视觉反馈效果
        - 通过信号-槽机制与外部通信
        - 低耦合设计，不直接依赖DataManager
        - 支持未保存状态显示（●）
    """
    
    tab_clicked = pyqtSignal(str)
    tab_close_requested = pyqtSignal(str)
    tab_moved = pyqtSignal(int, int)
    file_modified = pyqtSignal(str, bool)
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.file_path_map = {}
        self._is_closing = False  # 标记是否正在关闭标签
        self.dirty_files = {}  # 跟踪未保存状态的字典
        
        self.setTabsClosable(True)
        self.setMovable(True)
        self.setElideMode(Qt.ElideRight)
        
        self.setStyleSheet("""
            QTabBar::tab {
                padding: 4px 12px;
                margin: 2px;
                border: 1px solid #d0d7e3;
                border-bottom: none;
                border-top-left-radius: 4px;
                border-top-right-radius: 4px;
                background-color: #f5f7fa;
                font-size: 10px;
            }
            QTabBar::tab:selected {
                background-color: #ffffff;
                border-bottom: 1px solid #ffffff;
            }
            QTabBar::tab:hover {
                background-color: #e8ecf1;
            }
            QTabBar::close-button {
                image: none;
                border: none;
                padding: 2px;
            }
            QTabBar::close-button:hover {
                background-color: #ffcccc;
                border-radius: 2px;
            }
        """)
        
        self.currentChanged.connect(self._on_current_changed)
        self.tabCloseRequested.connect(self._on_tab_close_requested)
        self.tabMoved.connect(self._on_tab_moved)
    
    def add_tab(self, file_path, show_dirty=False):
        """
        添加文档标签
        
        参数:
            file_path (str): 文档文件路径
            show_dirty (bool): 是否显示未保存圆点，默认False
            
        返回:
            int: 新增标签的索引
            
        副作用:
            添加标签到标签栏，更新file_path_map
        """
        # 规范化文件路径
        file_path = normalize_path(file_path)
        file_name = os.path.basename(file_path)
        if show_dirty:
            tab_text = f"{file_name} ●"
        else:
            tab_text = file_name
        index = self.addTab(tab_text)
        self.file_path_map[index] = file_path
        if show_dirty:
            self.dirty_files[file_path] = True
        return index
    
    def _update_tab_text(self, file_path, is_dirty):
        """
        更新标签文本，处理圆点显示
        
        参数:
            file_path (str): 文件路径
            is_dirty (bool): 是否显示未保存圆点
        """
        file_path = normalize_path(file_path)
        for index, path in self.file_path_map.items():
            if path == file_path:
                file_name = os.path.basename(file_path)
                if is_dirty:
                    tab_text = f"{file_name} ●"
                else:
                    tab_text = file_name
                self.setTabText(index, tab_text)
                break
    
    def set_tab_dirty(self, file_path):
        """
        设置文件为未保存状态
        
        参数:
            file_path (str): 文件路径
        """
        file_path = normalize_path(file_path)
        self.dirty_files[file_path] = True
        self._update_tab_text(file_path, True)
        self.file_modified.emit(file_path, True)
    
    def set_tab_clean(self, file_path):
        """
        清除文件的未保存状态
        
        参数:
            file_path (str): 文件路径
        """
        file_path = normalize_path(file_path)
        if file_path in self.dirty_files:
            del self.dirty_files[file_path]
        self._update_tab_text(file_path, False)
        self.file_modified.emit(file_path, False)
    
    def remove_tab(self, file_path):
        """
        移除文档标签
        
        参数:
            file_path (str): 要移除的文档文件路径
            
        返回:
            bool: 移除成功返回True，失败返回False
            
        副作用:
            从标签栏移除标签，更新file_path_map
        """
        # 规范化文件路径
        file_path = normalize_path(file_path)
        for index, path in list(self.file_path_map.items()):
            if path == file_path:
                self.removeTab(index)
                del self.file_path_map[index]
                self._rebuild_file_path_map()
                return True
        return False
    
    def set_current_tab(self, file_path):
        """
        设置当前标签
        
        参数:
            file_path (str): 要设置为当前的文档文件路径
            
        返回:
            bool: 设置成功返回True，失败返回False
            
        副作用:
            切换当前标签
        """
        # 规范化文件路径
        file_path = normalize_path(file_path)
        for index, path in self.file_path_map.items():
            if path == file_path:
                self.setCurrentIndex(index)
                return True
        return False
    
    def get_current_file_path(self):
        """
        获取当前标签对应的文件路径
        
        返回:
            str or None: 当前文件路径
        """
        current_index = self.currentIndex()
        return self.file_path_map.get(current_index)
    
    def _rebuild_file_path_map(self):
        """
        重建文件路径映射
        
        当标签被移除或移动后，索引会变化，需要重建映射关系
        """
        new_map = {}
        for i in range(self.count()):
            original_index = None
            for idx, path in self.file_path_map.items():
                if idx < i and idx not in new_map:
                    continue
                if self.tabText(i) == os.path.basename(path):
                    original_index = idx
                    break
            if original_index is not None:
                new_map[i] = self.file_path_map[original_index]
        self.file_path_map = new_map
    
    def _on_current_changed(self, index):
        """
        当前标签改变时的槽函数
        
        参数:
            index (int): 新的当前标签索引
            
        副作用:
            发出tab_clicked信号（除非正在关闭标签）
        """
        # 如果正在关闭标签，不处理标签切换
        if self._is_closing:
            return
        
        if index in self.file_path_map:
            self.tab_clicked.emit(self.file_path_map[index])
    
    def _on_tab_close_requested(self, index):
        """
        标签关闭请求时的槽函数
        
        参数:
            index (int): 请求关闭的标签索引
            
        副作用:
            发出tab_close_requested信号
        """
        if index in self.file_path_map:
            # 设置正在关闭标签的标志
            self._is_closing = True
            try:
                self.tab_close_requested.emit(self.file_path_map[index])
            finally:
                # 延迟重置关闭标志，确保所有信号处理完成
                from PyQt5.QtCore import QTimer
                QTimer.singleShot(100, self._reset_closing_flag)
    
    def _reset_closing_flag(self):
        """重置关闭标签标志"""
        self._is_closing = False
    
    def _on_tab_moved(self, from_index, to_index):
        """
        标签移动时的槽函数
        
        参数:
            from_index (int): 移动前的索引
            to_index (int): 移动后的索引
            
        副作用:
            重建file_path_map，发出tab_moved信号
        """
        self._rebuild_file_path_map()
        self.tab_moved.emit(from_index, to_index)
