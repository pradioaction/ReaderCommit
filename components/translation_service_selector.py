from PyQt5.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QFrame
from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5.QtGui import QFont
from .switch_button import SwitchButton


class TranslationServiceItem(QFrame):
    """单个翻译服务项"""
    
    selected = pyqtSignal(str)
    
    def __init__(self, service_id, service_name, service_description, parent=None):
        super().__init__(parent)
        self._service_id = service_id
        self._service_name = service_name
        self._service_description = service_description
        self._is_selected = False
        
        self.init_ui()
    
    def init_ui(self):
        """初始化界面"""
        layout = QHBoxLayout()
        layout.setContentsMargins(10, 10, 10, 10)
        self.setLayout(layout)
        
        # 服务信息区域
        info_layout = QVBoxLayout()
        info_layout.setSpacing(5)
        
        # 服务名称
        name_label = QLabel(self._service_name)
        name_label.setFont(QFont("Arial", 12, QFont.Bold))
        info_layout.addWidget(name_label)
        
        # 服务描述
        desc_label = QLabel(self._service_description)
        desc_label.setStyleSheet("color: gray;")
        desc_label.setWordWrap(True)
        info_layout.addWidget(desc_label)
        
        layout.addLayout(info_layout, 1)
        
        # 开关按钮
        self.switch_button = SwitchButton()
        self.switch_button.statusChanged.connect(self._on_switch_changed)
        layout.addWidget(self.switch_button)
        
        # 设置样式
        self.setFrameStyle(QFrame.Box | QFrame.Plain)
        self.setStyleSheet("""
            TranslationServiceItem {
                background-color: #f5f5f5;
                border: 1px solid #e0e0e0;
                border-radius: 5px;
            }
            TranslationServiceItem:hover {
                background-color: #e8e8e8;
            }
            TranslationServiceItem[selected="true"] {
                background-color: #e3f2fd;
                border: 2px solid #2196f3;
            }
        """)
    
    def _on_switch_changed(self, checked):
        """当开关状态改变时"""
        if checked:
            self.selected.emit(self._service_id)
    
    def set_selected(self, selected):
        """设置选中状态"""
        self._is_selected = selected
        self.switch_button.set_checked(selected)
        self.setProperty("selected", str(selected).lower())
        self.style().unpolish(self)
        self.style().polish(self)
    
    def is_selected(self):
        """获取选中状态"""
        return self._is_selected
    
    def get_service_id(self):
        """获取服务ID"""
        return self._service_id


class TranslationServiceSelector(QWidget):
    """翻译服务选择器 - 可扩展的互斥选择组件"""
    
    serviceChanged = pyqtSignal(str)
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self._services = {}
        self._current_service = None
        
        self.init_ui()
    
    def init_ui(self):
        """初始化界面"""
        self._layout = QVBoxLayout()
        self._layout.setSpacing(10)
        self.setLayout(self._layout)
    
    def add_service(self, service_id, service_name, service_description):
        """
        添加翻译服务
        
        参数:
            service_id (str): 服务唯一标识符
            service_name (str): 服务名称
            service_description (str): 服务描述
        
        说明:
            新增翻译服务时只需调用此方法，无需修改其他代码
        """
        if service_id in self._services:
            print(f"服务 {service_id} 已存在")
            return
        
        # 创建服务项
        service_item = TranslationServiceItem(service_id, service_name, service_description)
        service_item.selected.connect(self._on_service_selected)
        
        self._services[service_id] = service_item
        self._layout.addWidget(service_item)
    
    def remove_service(self, service_id):
        """
        移除翻译服务
        
        参数:
            service_id (str): 服务唯一标识符
        """
        if service_id not in self._services:
            print(f"服务 {service_id} 不存在")
            return
        
        service_item = self._services.pop(service_id)
        self._layout.removeWidget(service_item)
        service_item.deleteLater()
        
        # 如果移除的是当前选中的服务，取消选择
        if self._current_service == service_id:
            self._current_service = None
    
    def select_service(self, service_id):
        """
        选择翻译服务
        
        参数:
            service_id (str): 服务唯一标识符
        """
        if service_id not in self._services:
            print(f"服务 {service_id} 不存在")
            return
        
        # 互斥选择：取消其他所有服务的选中状态
        for sid, item in self._services.items():
            if sid != service_id:
                item.set_selected(False)
        
        # 选中当前服务
        self._services[service_id].set_selected(True)
        self._current_service = service_id
        self.serviceChanged.emit(service_id)
    
    def get_current_service(self):
        """获取当前选中的服务ID"""
        return self._current_service
    
    def get_services(self):
        """获取所有服务的列表"""
        return list(self._services.keys())
    
    def _on_service_selected(self, service_id):
        """当服务被选中时"""
        self.select_service(service_id)
    
    def clear(self):
        """清空所有服务"""
        for service_id in list(self._services.keys()):
            self.remove_service(service_id)
