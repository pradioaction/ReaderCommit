from PyQt5.QtWidgets import QTabBar
from PyQt5.QtCore import pyqtSignal, Qt, QPoint, QRect
from PyQt5.QtGui import QPainter, QColor, QPen
import os


DOCUMENT_TAB = 'document'
SETTINGS_TAB = 'settings'


def normalize_path(path):
    """
    规范化文件路径，确保路径分隔符统一，并且消除相对路径部分
    """
    if path:
        path = os.path.normpath(path)
        path = os.path.abspath(path)
    return path


class AdvancedDocumentTabBar(QTabBar):
    """
    高级文档标签栏组件，继承自QTabBar
    
    负责显示和管理文档标签，支持添加、移除、切换标签，
    支持标签拖放重排，并通过Qt信号与外部组件通信。
    提供高级状态指示和鼠标悬停交互功能。
    
    核心特性:
        - 显示文档标签，标签标题为文件名
        - 支持自定义绘制的状态指示器和关闭按钮
        - 未保存状态：在关闭按钮位置显示圆形圆点
        - 鼠标悬停：切换显示标准关闭按钮
        - 平滑的状态切换动画
        - 支持标签拖放重排（使用QTabBar原生功能）
        - 通过信号-槽机制与外部通信
        - 低耦合设计，不直接依赖DataManager
    """
    
    tab_clicked = pyqtSignal(str)
    tab_close_requested = pyqtSignal(str)
    tab_moved = pyqtSignal(int, int)
    file_modified = pyqtSignal(str, bool)
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.file_path_map = {}
        self._is_closing = False
        self.dirty_files = {}
        
        self.tab_data = {}
        self.hovered_index = -1
        
        self.indicator_color = QColor(255, 140, 0)
        self.indicator_size = 8
        self.close_button_color = QColor(100, 100, 100)
        self.animation_duration = 200
        
        self.setTabsClosable(True)
        self.setMovable(True)
        self.setElideMode(Qt.ElideRight)
        self.setMouseTracking(True)
        self.setExpanding(False)
        
        self.setStyleSheet("""
            QTabBar::tab {
                padding: 4px 20px 4px 8px;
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
                padding: 0px;
                width: 0px;
                height: 0px;
            }
        """)
        
        self.currentChanged.connect(self._on_current_changed)
        self.tabCloseRequested.connect(self._on_tab_close_requested)
        self.tabMoved.connect(self._on_tab_moved)
    
    def add_tab(self, file_path, show_dirty=False, tab_type=DOCUMENT_TAB):
        """
        添加文档标签
        
        参数:
            file_path (str): 文档文件路径
            show_dirty (bool): 是否显示未保存状态，默认False
            tab_type (str): 标签类型，默认 DOCUMENT_TAB
            
        返回:
            int: 新增标签的索引
            
        副作用:
            添加标签到标签栏，更新file_path_map和tab_data
        """
        file_path = normalize_path(file_path)
        file_name = os.path.basename(file_path)
        if tab_type == SETTINGS_TAB:
            display_name = f'⚙️ {file_name}'
        else:
            display_name = file_name
        index = self.addTab(display_name)
        self.file_path_map[index] = file_path
        
        self.tab_data[index] = {
            'is_dirty': show_dirty,
            'opacity': 1.0,
            'is_hovered': False,
            'tab_type': tab_type
        }
        
        if show_dirty:
            self.dirty_files[file_path] = True
        
        return index
    
    def set_tab_dirty(self, file_path):
        """
        设置文件为未保存状态
        
        参数:
            file_path (str): 文件路径
        """
        file_path = normalize_path(file_path)
        self.dirty_files[file_path] = True
        
        for index, path in self.file_path_map.items():
            if path == file_path:
                if index in self.tab_data:
                    self.tab_data[index]['is_dirty'] = True
                    self.update()
                break
        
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
        
        for index, path in self.file_path_map.items():
            if path == file_path:
                if index in self.tab_data:
                    self.tab_data[index]['is_dirty'] = False
                    self.update()
                break
        
        self.file_modified.emit(file_path, False)
    
    def remove_tab(self, file_path):
        """
        移除文档标签
        
        参数:
            file_path (str): 要移除的文档文件路径
            
        返回:
            bool: 移除成功返回True，失败返回False
            
        副作用:
            从标签栏移除标签，更新file_path_map和tab_data
        """
        file_path = normalize_path(file_path)
        for index, path in list(self.file_path_map.items()):
            if path == file_path:
                self.removeTab(index)
                del self.file_path_map[index]
                if index in self.tab_data:
                    del self.tab_data[index]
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
        重建文件路径映射和标签数据
        
        当标签被移除或移动后，索引会变化，需要重建映射关系
        """
        new_map = {}
        new_tab_data = {}
        
        for i in range(self.count()):
            original_index = None
            tab_text = self.tabText(i)
            for idx, path in self.file_path_map.items():
                if idx < i and idx in new_map:
                    continue
                base_name = os.path.basename(path)
                if tab_text == base_name or tab_text == f'⚙️ {base_name}':
                    original_index = idx
                    break
            
            if original_index is not None:
                new_map[i] = self.file_path_map[original_index]
                if original_index in self.tab_data:
                    new_tab_data[i] = self.tab_data[original_index]
        
        self.file_path_map = new_map
        self.tab_data = new_tab_data
    
    def mouseMoveEvent(self, event):
        """
        处理鼠标移动事件，检测悬停在标签上
        
        参数:
            event (QMouseEvent): 鼠标事件对象
        """
        pos = event.pos()
        index = self.tabAt(pos)
        
        if index != self.hovered_index:
            old_index = self.hovered_index
            self.hovered_index = index
            
            if old_index >= 0 and old_index in self.tab_data:
                self.tab_data[old_index]['is_hovered'] = False
            
            if index >= 0 and index in self.tab_data:
                self.tab_data[index]['is_hovered'] = True
            
            self.update()
        
        super().mouseMoveEvent(event)
    
    def leaveEvent(self, event):
        """
        处理鼠标离开事件
        
        参数:
            event (QEvent): 事件对象
        """
        if self.hovered_index >= 0 and self.hovered_index in self.tab_data:
            self.tab_data[self.hovered_index]['is_hovered'] = False
            self.hovered_index = -1
            self.update()
        
        super().leaveEvent(event)
    
    def paintEvent(self, event):
        """
        自定义绘制事件，绘制标签和状态指示器/关闭按钮
        
        参数:
            event (QPaintEvent): 绘制事件对象
        """
        super().paintEvent(event)
        
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        
        for index in range(self.count()):
            if index not in self.tab_data:
                continue
            
            tab_rect = self.tabRect(index)
            data = self.tab_data[index]
            
            is_dirty = data.get('is_dirty', False)
            is_hovered = data.get('is_hovered', False)
            
            button_rect = self._get_close_button_rect(tab_rect)
            
            if is_hovered or not is_dirty:
                self._draw_close_button(painter, button_rect)
            else:
                self._draw_status_indicator(painter, button_rect)
    
    def _get_close_button_rect(self, tab_rect):
        """
        获取关闭按钮的绘制区域
        
        参数:
            tab_rect (QRect): 标签的矩形区域
            
        返回:
            QRect: 关闭按钮的矩形区域
        """
        button_size = 14
        x = tab_rect.right() - button_size - 4
        y = tab_rect.top() + (tab_rect.height() - button_size) // 2
        return QRect(x, y, button_size, button_size)
    
    def _draw_status_indicator(self, painter, rect):
        """
        绘制状态指示器（未保存圆点）
        
        参数:
            painter (QPainter): 绘制器对象
            rect (QRect): 绘制区域
        """
        center_x = rect.center().x()
        center_y = rect.center().y()
        
        painter.save()
        painter.setBrush(self.indicator_color)
        painter.setPen(Qt.NoPen)
        painter.drawEllipse(QPoint(center_x, center_y), self.indicator_size // 2, self.indicator_size // 2)
        painter.restore()
    
    def _draw_close_button(self, painter, rect):
        """
        绘制关闭按钮（×符号）
        
        参数:
            painter (QPainter): 绘制器对象
            rect (QRect): 绘制区域
        """
        center_x = rect.center().x()
        center_y = rect.center().y()
        line_length = 4
        
        painter.save()
        pen = QPen(self.close_button_color, 2)
        pen.setCapStyle(Qt.RoundCap)
        painter.setPen(pen)
        
        painter.drawLine(
            center_x - line_length, center_y - line_length,
            center_x + line_length, center_y + line_length
        )
        painter.drawLine(
            center_x + line_length, center_y - line_length,
            center_x - line_length, center_y + line_length
        )
        painter.restore()
    
    def mousePressEvent(self, event):
        """
        处理鼠标按下事件，检测关闭按钮点击
        
        参数:
            event (QMouseEvent): 鼠标事件对象
        """
        pos = event.pos()
        index = self.tabAt(pos)
        
        if index >= 0 and index in self.file_path_map:
            tab_rect = self.tabRect(index)
            button_rect = self._get_close_button_rect(tab_rect)
            
            if button_rect.contains(pos):
                self.tab_close_requested.emit(self.file_path_map[index])
                return
        
        super().mousePressEvent(event)
    
    def _on_current_changed(self, index):
        """
        当前标签改变时的槽函数
        
        参数:
            index (int): 新的当前标签索引
            
        副作用:
            发出tab_clicked信号（除非正在关闭标签）
        """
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
            self._is_closing = True
            try:
                self.tab_close_requested.emit(self.file_path_map[index])
            finally:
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
            重建file_path_map和tab_data，发出tab_moved信号
        """
        self._rebuild_file_path_map()
        self.tab_moved.emit(from_index, to_index)
