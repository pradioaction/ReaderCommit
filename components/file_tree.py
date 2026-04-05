from PyQt5.QtWidgets import QWidget, QVBoxLayout, QTreeWidget, QTreeWidgetItem, QFileDialog, QMenu, QAction
from PyQt5.QtCore import Qt, pyqtSignal
import os


def normalize_path(path):
    """
    规范化文件路径，确保路径分隔符统一，并且消除相对路径部分
    """
    if path:
        path = os.path.normpath(path)
        path = os.path.abspath(path)
    return path


class FileTree(QWidget):
    """
    文件树组件类，继承自QWidget
    
    该类提供了一个树形视图，用于显示文件夹结构和支持的文件。
    支持文件夹的打开、刷新和文件的双击选择，以及右键菜单操作。
    
    核心特性:
        - 树形结构显示文件夹和文件
        - 支持多种文件格式（可动态添加）
        - 文件夹和文件的右键菜单
        - 文件双击和文件夹加载信号
    """
    
    file_double_clicked = pyqtSignal(str)
    folder_loaded = pyqtSignal(str)
    
    def __init__(self):
        """
        初始化FileTree实例
        
        创建树视图控件、设置布局、初始化支持的文件格式列表，
        并配置右键菜单。
        
        参数:
            无
            
        副作用:
            初始化UI组件、信号连接和内部状态
            
        异常:
            无
        """
        super().__init__()
        layout = QVBoxLayout()
        self.setLayout(layout)
        
        self.supported_formats = ['.json', '.txt', '.md', '.readhis']
        
        self.tree = QTreeWidget()
        self.tree.setHeaderHidden(True)
        self.tree.setContextMenuPolicy(Qt.CustomContextMenu)
        self.tree.customContextMenuRequested.connect(self.show_context_menu)
        self.tree.itemDoubleClicked.connect(self.on_item_double_clicked)
        layout.addWidget(self.tree)
        
        self.current_folder = None
        
        self.add_context_menu()
    
    def add_supported_format(self, extension):
        """
        动态添加支持的文件格式
        
        将新的文件扩展名添加到支持的格式列表中。如果扩展名不包含
        前导点，会自动添加。
        
        参数:
            extension (str): 要添加的文件扩展名
            
        返回:
            无
            
        副作用:
            更新supported_formats列表
            
        异常:
            无
        """
        if not extension.startswith('.'):
            extension = '.' + extension
        if extension not in self.supported_formats:
            self.supported_formats.append(extension)
    
    def is_supported_format(self, filename):
        """
        检查文件是否是支持的格式
        
        根据文件扩展名判断文件是否在支持的格式列表中。
        
        参数:
            filename (str): 要检查的文件名
            
        返回:
            bool: 文件格式被支持返回True，否则返回False
            
        副作用:
            无
            
        异常:
            无
        """
        _, ext = os.path.splitext(filename)
        return ext.lower() in self.supported_formats
    
    def load_folder(self, folder_path):
        """
        加载指定文件夹
        
        清空树视图，加载指定文件夹及其所有子文件夹和支持的文件，
        并展开根节点。
        
        参数:
            folder_path (str): 要加载的文件夹路径
            
        返回:
            bool: 加载成功返回True，失败返回False
            
        副作用:
            清空并重新填充树视图，更新current_folder，
            发出folder_loaded信号
            
        异常:
            无
        """
        if not os.path.exists(folder_path):
            return False
        
        self.current_folder = folder_path
        self.tree.clear()
        
        root_name = os.path.basename(folder_path)
        root = QTreeWidgetItem(self.tree, [root_name])
        root.setData(0, Qt.UserRole, folder_path)
        
        self._load_folder_contents(folder_path, root)
        root.setExpanded(True)
        
        self.folder_loaded.emit(folder_path)
        return True
    
    def _load_folder_contents(self, folder_path, parent_item):
        """
        递归加载文件夹内容
        
        内部辅助方法，递归加载指定文件夹的内容，包括子文件夹和支持的文件。
        
        参数:
            folder_path (str): 要加载的文件夹路径
            parent_item (QTreeWidgetItem): 父树节点
            
        返回:
            无
            
        副作用:
            向parent_item添加子节点
            
        异常:
            无（异常被捕获并打印）
        """
        try:
            items = os.listdir(folder_path)
            items.sort()
            
            for item_name in items:
                item_path = os.path.join(folder_path, item_name)
                
                if os.path.isdir(item_path):
                    folder_item = QTreeWidgetItem(parent_item, [item_name])
                    folder_item.setData(0, Qt.UserRole, item_path)
                    self._load_folder_contents(item_path, folder_item)
                elif os.path.isfile(item_path) and self.is_supported_format(item_name):
                    # 不再过滤掉 .readhis 文件，显示在文件树中
                    # if not item_name.lower().endswith('.readhis'):
                    file_item = QTreeWidgetItem(parent_item, [item_name])
                    file_item.setData(0, Qt.UserRole, item_path)
        except Exception as e:
            print(f"加载文件夹内容错误: {e}")
    
    def open_folder_dialog(self):
        """
        打开文件夹选择对话框
        
        显示系统文件夹选择对话框，用户选择后加载该文件夹。
        
        参数:
            无
            
        返回:
            无
            
        副作用:
            可能显示对话框，可能加载文件夹
            
        异常:
            无
        """
        folder_path = QFileDialog.getExistingDirectory(self, "选择文件夹")
        if folder_path:
            self.load_folder(folder_path)
    
    def on_item_double_clicked(self, item, column):
        """
        处理树项双击事件
        
        当双击树中的项时，如果该项是文件，则发出file_double_clicked信号。
        
        参数:
            item (QTreeWidgetItem): 被双击的树项
            column (int): 被双击的列索引
            
        返回:
            无
            
        副作用:
            可能发出file_double_clicked信号
            
        异常:
            无
        """
        item_path = item.data(0, Qt.UserRole)
        if item_path and os.path.isfile(item_path):
            # 规范化文件路径
            item_path = normalize_path(item_path)
            self.file_double_clicked.emit(item_path)
    
    def add_context_menu(self):
        """
        添加右键菜单
        
        创建并配置右键菜单，包含打开文件夹和刷新操作。
        
        参数:
            无
            
        返回:
            无
            
        副作用:
            初始化context_menu属性
            
        异常:
            无
        """
        self.context_menu = QMenu(self)
        
        open_folder_action = QAction("打开文件夹...", self)
        open_folder_action.triggered.connect(self.open_folder_dialog)
        self.context_menu.addAction(open_folder_action)
        
        self.context_menu.addSeparator()
        
        refresh_action = QAction("刷新", self)
        refresh_action.triggered.connect(self.refresh)
        self.context_menu.addAction(refresh_action)
    
    def show_context_menu(self, position):
        """
        显示右键菜单
        
        在指定位置显示右键菜单。
        
        参数:
            position (QPoint): 菜单显示的位置（相对于树控件）
            
        返回:
            无
            
        副作用:
            显示右键菜单
            
        异常:
            无
        """
        self.context_menu.exec_(self.tree.mapToGlobal(position))
    
    def refresh(self):
        """
        刷新当前文件夹
        
        重新加载当前打开的文件夹，更新树视图内容。
        
        参数:
            无
            
        返回:
            无
            
        副作用:
            重新加载文件夹，更新树视图
            
        异常:
            无
        """
        if self.current_folder:
            self.load_folder(self.current_folder)
