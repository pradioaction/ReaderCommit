from PyQt5.QtWidgets import QMenuBar, QMenu, QAction
from PyQt5.QtCore import pyqtSignal

class MenuBar(QMenuBar):
    """菜单栏类，包含文件和编辑菜单"""
    # 文件菜单信号
    new_file = pyqtSignal()
    open_file = pyqtSignal()
    save_file = pyqtSignal()
    save_as_file = pyqtSignal()
    exit_app = pyqtSignal()
    
    # 编辑菜单信号
    undo_action = pyqtSignal()
    redo_action = pyqtSignal()
    cut_action = pyqtSignal()
    copy_action = pyqtSignal()
    paste_action = pyqtSignal()
    select_all = pyqtSignal()
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setStyleSheet("background-color: transparent; color: #e0e0e0;")
        self._create_menus()
    
    def _create_menus(self):
        """创建菜单"""
        # 文件菜单
        file_menu = self.addMenu("文件")
        
        new_action = QAction("新建", self)
        new_action.triggered.connect(self.new_file.emit)
        file_menu.addAction(new_action)
        
        open_action = QAction("打开", self)
        open_action.triggered.connect(self.open_file.emit)
        file_menu.addAction(open_action)
        
        save_action = QAction("保存", self)
        save_action.triggered.connect(self.save_file.emit)
        file_menu.addAction(save_action)
        
        save_as_action = QAction("另存为", self)
        save_as_action.triggered.connect(self.save_as_file.emit)
        file_menu.addAction(save_as_action)
        
        file_menu.addSeparator()
        
        exit_action = QAction("退出", self)
        exit_action.triggered.connect(self.exit_app.emit)
        file_menu.addAction(exit_action)
        
        # 编辑菜单
        edit_menu = self.addMenu("编辑")
        
        undo_action = QAction("撤销", self)
        undo_action.triggered.connect(self.undo_action.emit)
        edit_menu.addAction(undo_action)
        
        redo_action = QAction("重做", self)
        redo_action.triggered.connect(self.redo_action.emit)
        edit_menu.addAction(redo_action)
        
        edit_menu.addSeparator()
        
        cut_action = QAction("剪切", self)
        cut_action.triggered.connect(self.cut_action.emit)
        edit_menu.addAction(cut_action)
        
        copy_action = QAction("复制", self)
        copy_action.triggered.connect(self.copy_action.emit)
        edit_menu.addAction(copy_action)
        
        paste_action = QAction("粘贴", self)
        paste_action.triggered.connect(self.paste_action.emit)
        edit_menu.addAction(paste_action)
        
        edit_menu.addSeparator()
        
        select_all_action = QAction("全选", self)
        select_all_action.triggered.connect(self.select_all.emit)
        edit_menu.addAction(select_all_action)