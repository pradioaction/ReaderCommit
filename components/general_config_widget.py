from PyQt5.QtWidgets import QWidget, QVBoxLayout, QGroupBox, QFormLayout, QSpinBox, QLabel
from PyQt5.QtCore import Qt


class GeneralConfigWidget(QWidget):
    """
    通用设置组件类
    
    提供通用设置的界面。
    """
    
    def __init__(self, settings_manager, parent=None):
        """
        初始化通用设置组件
        
        参数:
            settings_manager (SettingsManager): 设置管理器
            parent (QWidget, optional): 父窗口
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
        self.setLayout(layout)
        
        # 通用设置分组
        general_group = QGroupBox("通用设置")
        general_layout = QFormLayout()
        
        # 系统字体大小
        self.system_font_size_spin = QSpinBox()
        self.system_font_size_spin.setRange(8, 72)
        self.system_font_size_spin.setSuffix(" 号")
        general_layout.addRow("系统字体大小:", self.system_font_size_spin)
        
        # 阅读文本字体大小
        self.reading_font_size_spin = QSpinBox()
        self.reading_font_size_spin.setRange(8, 72)
        self.reading_font_size_spin.setSuffix(" 号")
        general_layout.addRow("阅读文本字体大小:", self.reading_font_size_spin)
        
        # 最大同时打开文件数
        self.max_files_spin = QSpinBox()
        self.max_files_spin.setRange(1, 100)
        general_layout.addRow("最大同时打开文件数:", self.max_files_spin)
        
        # 允许的文件扩展名
        self.allowed_extensions_label = QLabel()
        general_layout.addRow("允许的文件扩展名:", self.allowed_extensions_label)
        
        # 最大文件大小
        self.max_file_size_spin = QSpinBox()
        self.max_file_size_spin.setRange(1, 1000)
        self.max_file_size_spin.setSuffix(" MB")
        general_layout.addRow("最大文件大小:", self.max_file_size_spin)
        
        general_group.setLayout(general_layout)
        layout.addWidget(general_group)
        
        # 添加弹性空间
        layout.addStretch()
    
    def load_settings(self):
        """
        从设置管理器加载设置
        """
        try:
            # 加载系统字体大小
            system_font_size = self.settings_manager.get("general.system_font_size")
            self.system_font_size_spin.setValue(int(system_font_size))
            
            # 加载阅读文本字体大小
            reading_font_size = self.settings_manager.get("general.reading_font_size")
            self.reading_font_size_spin.setValue(int(reading_font_size))
            
            # 加载最大文件数
            max_files = self.settings_manager.get("general.max_files")
            self.max_files_spin.setValue(int(max_files))
            
            # 加载允许的文件扩展名
            allowed_extensions = self.settings_manager.get("general.allowed_extensions")
            self.allowed_extensions_label.setText(str(allowed_extensions))
            
            # 加载最大文件大小
            max_file_size = self.settings_manager.get("general.max_file_size")
            self.max_file_size_spin.setValue(int(max_file_size / (1024 * 1024)))
        except Exception as e:
            print(f"加载通用设置失败: {e}")
    
    def save_settings(self):
        """
        保存设置到设置管理器
        """
        try:
            # 保存系统字体大小
            self.settings_manager.set("general.system_font_size", self.system_font_size_spin.value())
            
            # 保存阅读文本字体大小
            self.settings_manager.set("general.reading_font_size", self.reading_font_size_spin.value())
            
            # 保存最大文件数
            self.settings_manager.set("general.max_files", self.max_files_spin.value())
            
            # 保存最大文件大小
            max_file_size_bytes = self.max_file_size_spin.value() * 1024 * 1024
            self.settings_manager.set("general.max_file_size", max_file_size_bytes)
        except Exception as e:
            print(f"保存通用设置失败: {e}")
