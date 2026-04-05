from PyQt5.QtWidgets import QWidget, QVBoxLayout
from PyQt5.QtCore import Qt
from components import PanelTitleBar
from .advanced_document_tab_bar import AdvancedDocumentTabBar, normalize_path



class TabbedPanelTitleBar(QWidget):
    """
    带标签栏的面板标题栏组件
    
    组合PanelTitleBar和DocumentTabBar，提供与DataManager连接的接口，
    通过信号-槽机制实现低耦合通信。
    
    核心特性:
        - 组合现有PanelTitleBar保持原有功能
        - 集成DocumentTabBar显示文档标签
        - 提供connect_data_manager方法连接DataManager
        - 完全通过信号-槽通信，低耦合设计
    """
    
    def __init__(self, title, parent=None):
        super().__init__(parent)
        self.data_manager = None
        self._setup_ui(title)
    
    def _setup_ui(self, title):
        """
        设置UI布局
        
        参数:
            title (str): 面板标题
        """
        layout = QVBoxLayout()
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        self.setLayout(layout)
        
        self.title_bar = PanelTitleBar(title)
        layout.addWidget(self.title_bar)
        
        self.tab_bar = AdvancedDocumentTabBar()
        layout.addWidget(self.tab_bar)
    
    def connect_data_manager(self, data_manager):
        """
        连接DataManager
        
        参数:
            data_manager (DataManager): 数据管理器实例
            
        副作用:
            连接DataManager的信号到相应槽函数
            连接标签栏的信号到DataManager的方法
        """
        self.data_manager = data_manager
        
        data_manager.file_opened.connect(self._on_file_opened)
        data_manager.file_closed.connect(self._on_file_closed)
        data_manager.file_switched.connect(self._on_file_switched)
        data_manager.file_modified.connect(self._on_file_modified)
        
        self.tab_bar.tab_clicked.connect(data_manager.switch_to_file)
        self.tab_bar.tab_close_requested.connect(data_manager.close_file)
        
        open_files = data_manager.get_open_files()
        for file_path in open_files:
            self.tab_bar.add_tab(file_path)
        
        current_path = data_manager.get_current_file_path()
        if current_path:
            self.tab_bar.set_current_tab(current_path)
    
    def _on_file_modified(self, file_path, is_dirty):
        """
        文件修改状态变化时的槽函数
        
        参数:
            file_path (str): 文件路径
            is_dirty (bool): 是否为未保存状态
        """
        if is_dirty:
            self.tab_bar.set_tab_dirty(file_path)
        else:
            self.tab_bar.set_tab_clean(file_path)
    
    def _on_file_opened(self, file_path):
        """
        文件打开时的槽函数
        
        参数:
            file_path (str): 打开的文件路径
            
        副作用:
            添加标签到标签栏
        """
        # 规范化文件路径
        file_path = normalize_path(file_path)
        self.tab_bar.add_tab(file_path)
        self.tab_bar.set_current_tab(file_path)
    
    def _on_file_closed(self, file_path):
        """
        文件关闭时的槽函数
        
        参数:
            file_path (str): 关闭的文件路径
            
        副作用:
            从标签栏移除标签
        """
        # 规范化文件路径
        file_path = normalize_path(file_path)
        self.tab_bar.remove_tab(file_path)
    
    def _on_file_switched(self, old_path, new_path):
        """
        文件切换时的槽函数
        
        参数:
            old_path (str): 旧的文件路径
            new_path (str): 新的文件路径
            
        副作用:
            切换标签栏当前标签
        """
        if new_path:
            # 规范化文件路径
            new_path = normalize_path(new_path)
            self.tab_bar.set_current_tab(new_path)
