
from PyQt5.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QGroupBox, QFrame
from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5.QtGui import QFont
from .switch_button import SwitchButton
from .translation_service_selector import TranslationServiceSelector


class TranslationServiceWidget(QWidget):
    """
    翻译服务设置组件
    
    用于管理翻译服务的选择和配置
    """
    
    service_changed = pyqtSignal(str)
    enabled_changed = pyqtSignal(bool)
    
    def __init__(self, settings_manager, parent=None):
        """
        初始化翻译服务设置组件
        
        参数:
            settings_manager: 设置管理器
            parent: 父窗口
        """
        super().__init__(parent)
        self.settings_manager = settings_manager
        self.init_ui()
        self.load_settings()
    
    def init_ui(self):
        """
        初始化界面
        """
        layout = QVBoxLayout()
        layout.setSpacing(20)
        layout.setContentsMargins(0, 0, 0, 0)
        self.setLayout(layout)
        
        # 标题
        title = QLabel("翻译服务设置")
        title.setFont(QFont("Microsoft YaHei", 18, QFont.Bold))
        layout.addWidget(title)
        
        # 启用翻译服务开关
        enable_group = QGroupBox("启用翻译服务")
        enable_layout = QHBoxLayout()
        enable_layout.addWidget(QLabel("是否启用翻译服务功能:"))
        
        self.enable_switch = SwitchButton()
        self.enable_switch.setFixedSize(60, 30)
        self.enable_switch.statusChanged.connect(self.on_enable_changed)
        enable_layout.addWidget(self.enable_switch)
        enable_layout.addStretch()
        enable_group.setLayout(enable_layout)
        layout.addWidget(enable_group)
        
        # 翻译服务选择器
        selector_group = QGroupBox("选择翻译服务")
        selector_layout = QVBoxLayout()
        
        self.service_selector = TranslationServiceSelector()
        self.service_selector.serviceChanged.connect(self.on_service_selected)
        
        # 添加默认的翻译服务
        self._add_default_services()
        
        selector_layout.addWidget(self.service_selector)
        selector_group.setLayout(selector_layout)
        layout.addWidget(selector_group)
        
        layout.addStretch()
    
    def _add_default_services(self):
        """
        添加默认的翻译服务
        """
        # 添加 Ollama 翻译服务
        self.service_selector.add_service(
            service_id="ollama",
            service_name="Ollama 本地模型",
            service_description="使用本地 Ollama 模型进行翻译"
        )
        
        # 这里可以轻松添加更多翻译服务，例如：
        # self.service_selector.add_service(
        #     service_id="baidu",
        #     name="百度翻译",
        #     description="使用百度翻译 API 进行翻译",
        #     icon=None
        # )
        # 
        # self.service_selector.add_service(
        #     service_id="google",
        #     name="谷歌翻译",
        #     description="使用谷歌翻译 API 进行翻译",
        #     icon=None
        # )
    
    def load_settings(self):
        """
        加载设置
        """
        try:
            # 加载启用状态
            enabled = self.settings_manager.get("translation.enabled")
            self.enable_switch.setChecked(enabled)
            
            # 加载选中的服务
            selected_service = self.settings_manager.get("translation.selected_service")
            self.service_selector.select_service(selected_service)
        except Exception as e:
            print(f"[ERROR] 加载翻译服务设置失败: {e}")
    
    def on_enable_changed(self, checked):
        """
        当启用状态改变时
        
        参数:
            checked: 是否启用
        """
        self.enabled_changed.emit(checked)
        # 启用或禁用服务选择器
        self.service_selector.setEnabled(checked)
    
    def on_service_selected(self, service_id):
        """
        当服务被选中时
        
        参数:
            service_id: 服务 ID
        """
        self.service_changed.emit(service_id)
    
    def save_settings(self):
        """
        保存设置
        """
        try:
            # 保存启用状态
            self.settings_manager.set("translation.enabled", self.enable_switch.isChecked())
            
            # 保存选中的服务
            selected_service = self.service_selector.get_current_service()
            if selected_service:
                self.settings_manager.set("translation.selected_service", selected_service)
        except Exception as e:
            print(f"[ERROR] 保存翻译服务设置失败: {e}")
    
    def get_selected_service(self):
        """
        获取当前选中的翻译服务
        
        返回:
            str: 服务 ID
        """
        return self.service_selector.get_current_service()
    
    def is_enabled(self):
        """
        检查翻译服务是否启用
        
        返回:
            bool: 是否启用
        """
        return self.enable_switch.isChecked()
