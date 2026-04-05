from PyQt5.QtWidgets import QDialog, QWidget, QVBoxLayout, QHBoxLayout, QListWidget, QGroupBox, QFormLayout, QSpinBox, QDoubleSpinBox, QCheckBox, QLineEdit, QPushButton, QLabel, QComboBox, QListWidgetItem, QMessageBox
from PyQt5.QtCore import Qt
from settingmanager import SettingsManager
from .ollama_config_widget import OllamaConfigWidget
from .general_config_widget import GeneralConfigWidget
from .translation_service_widget import TranslationServiceWidget


class SettingsWindow(QDialog):
    """
    设置窗口类
    
    显示和编辑应用程序的设置。
    """
    
    def __init__(self, parent=None):
        """
        初始化设置窗口
        
        参数:
            parent (QWidget, optional): 父窗口
        """
        super().__init__(parent)
        self.setWindowTitle("设置")
        self.setMinimumSize(900, 600)
        self.resize(1000, 700)
        self.settings_manager = SettingsManager()
        self.current_module = None
        self.current_custom_widget = None
        
        self.init_ui()
    
    def init_ui(self):
        """
        初始化界面
        """
        main_layout = QHBoxLayout()
        self.setLayout(main_layout)
        
        # 左侧模块列表
        self.module_list = QListWidget()
        self.module_list.setFixedWidth(150)
        self.module_list.itemClicked.connect(self.on_module_selected)
        main_layout.addWidget(self.module_list)
        
        # 右侧设置项
        self.settings_container = QWidget()
        self.settings_layout = QVBoxLayout()
        self.settings_container.setLayout(self.settings_layout)
        main_layout.addWidget(self.settings_container)
        
        # 加载模块列表
        self.load_modules()
    
    def load_modules(self):
        """
        加载模块列表
        """
        # 从模块配置中加载模块
        if hasattr(self.settings_manager, '_module_config'):
            for module_info in self.settings_manager._module_config.get('modules', []):
                module_name = module_info.get('name')
                module_description = module_info.get('description', module_name)
                item = QListWidgetItem(f"{module_name}\n{module_description}")
                item.setData(Qt.UserRole, module_name)
                self.module_list.addItem(item)
    
    def on_module_selected(self, item):
        """
        当模块被选中时
        
        参数:
            item (QListWidgetItem): 选中的模块项
        """
        module_name = item.data(Qt.UserRole)
        self.current_module = module_name
        self.load_settings(module_name)
    
    def load_settings(self, module_name):
        """
        加载模块的设置项
        
        参数:
            module_name (str): 模块名称
        """
        # 清空当前设置，包括布局和控件
        while self.settings_layout.count() > 0:
            item = self.settings_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
            elif item.layout():
                # 递归删除布局中的所有控件
                layout = item.layout()
                while layout.count() > 0:
                    layout_item = layout.takeAt(0)
                    if layout_item.widget():
                        layout_item.widget().deleteLater()
        
        # 检查是否有自定义组件
        self.current_custom_widget = None
        if module_name == 'ollama':
            # Ollama 模块使用自定义组件
            self.current_custom_widget = OllamaConfigWidget(self.settings_manager, self)
            self.settings_layout.addWidget(self.current_custom_widget)
        elif module_name == 'general':
            # 通用设置模块使用自定义组件
            self.current_custom_widget = GeneralConfigWidget(self.settings_manager, self)
            self.settings_layout.addWidget(self.current_custom_widget)
        elif module_name == 'translation':
            # 翻译服务模块使用自定义组件
            self.current_custom_widget = TranslationServiceWidget(self.settings_manager, self)
            self.settings_layout.addWidget(self.current_custom_widget)
        else:
            # 查找模块配置
            module_info = None
            if hasattr(self.settings_manager, '_module_config'):
                for m in self.settings_manager._module_config.get('modules', []):
                    if m.get('name') == module_name:
                        module_info = m
                        break
            
            if not module_info:
                # 添加保存按钮
                self._add_save_button()
                return
            
            # 创建模块标题
            module_title = QLabel(f"{module_info.get('description', module_name)}")
            module_title.setStyleSheet("font-size: 16px; font-weight: bold;")
            self.settings_layout.addWidget(module_title)
            
            # 创建设置项表单
            form_layout = QFormLayout()
            
            # 加载设置项
            for setting in module_info.get('settings', []):
                key = setting.get('key')
                setting_type = setting.get('type')
                describe = setting.get('describe', key)
                
                # 获取当前值
                try:
                    current_value = self.settings_manager.get(f"{module_name}.{key}")
                except:
                    current_value = setting.get('value')
                
                # 根据类型创建编辑器
                editor = self._create_editor(setting_type, key, current_value, module_name)
                if editor:
                    form_layout.addRow(describe, editor)
            
            # 添加到布局
            self.settings_layout.addLayout(form_layout)
        
        # 添加保存按钮
        self._add_save_button()
    
    def _create_editor(self, setting_type, key, current_value, module_name):
        """
        根据设置类型创建编辑器
        
        参数:
            setting_type (str): 设置类型
            key (str): 设置键名
            current_value: 当前值
            module_name (str): 模块名称
        
        返回:
            QWidget: 创建的编辑器
        """
        editor = None
        
        if setting_type == 'number':
            editor = self._create_number_editor(key, current_value, module_name)
        elif setting_type == 'boolean':
            editor = QCheckBox()
            editor.setChecked(bool(current_value))
            editor.stateChanged.connect(lambda value, k=key, m=module_name: self.on_setting_changed(m, k, bool(value)))
        elif setting_type == 'string':
            editor = QLineEdit()
            editor.setText(str(current_value))
            editor.textChanged.connect(lambda text, k=key, m=module_name: self.on_setting_changed(m, k, text))
        elif setting_type == 'array':
            # 对于数组类型，使用标签显示
            editor = QLabel(str(current_value))
        else:
            editor = QLineEdit()
            editor.setText(str(current_value))
            editor.textChanged.connect(lambda text, k=key, m=module_name: self.on_setting_changed(m, k, text))
        
        return editor
    
    def _create_number_editor(self, key, current_value, module_name):
        """
        创建数字类型编辑器
        
        参数:
            key (str): 设置键名
            current_value: 当前值
            module_name (str): 模块名称
        
        返回:
            QWidget: 创建的编辑器
        """
        if key == 'max_file_size':
            # 对于最大文件大小，使用 MB 单位
            editor = QSpinBox()
            editor.setRange(1, 1000)  # 最大 1000 MB
            editor.setValue(int(current_value / (1024 * 1024)))
            editor.valueChanged.connect(lambda value, k=key, m=module_name: self.on_setting_changed(m, k, value * 1024 * 1024))
        elif key == 'max_tokens':
            # 对于最大令牌数，设置较大的范围
            editor = QSpinBox()
            editor.setRange(1, 10000)  # 最大 10000 令牌
            editor.setValue(int(current_value))
            editor.valueChanged.connect(lambda value, k=key, m=module_name: self.on_setting_changed(m, k, value))
        elif key == 'font_size':
            # 对于字体大小，设置合理的范围
            editor = QSpinBox()
            editor.setRange(8, 72)  # 8-72 号字体
            editor.setValue(int(current_value))
            editor.valueChanged.connect(lambda value, k=key, m=module_name: self.on_setting_changed(m, k, value))
        elif key == 'max_files':
            # 对于最大文件数，设置合理的范围
            editor = QSpinBox()
            editor.setRange(1, 100)  # 最大 100 个文件
            editor.setValue(int(current_value))
            editor.valueChanged.connect(lambda value, k=key, m=module_name: self.on_setting_changed(m, k, value))
        elif key == 'timeout':
            # 对于超时时间，设置合理的范围
            editor = QSpinBox()
            editor.setRange(1, 300)  # 最大 300 秒
            editor.setValue(int(current_value))
            editor.valueChanged.connect(lambda value, k=key, m=module_name: self.on_setting_changed(m, k, value))
        elif key in ['temperature', 'repeat_penalty', 'tfs_z']:
            # 对于温度等，使用 QDoubleSpinBox
            editor = QDoubleSpinBox()
            editor.setRange(0.0, 2.0)
            editor.setSingleStep(0.1)
            editor.setValue(float(current_value))
            editor.valueChanged.connect(lambda value, k=key, m=module_name: self.on_setting_changed(m, k, value))
        elif key in ['top_k', 'num_gpu', 'repeat_last_n', 'num_keep']:
            # 对于这些整数，设置合理的范围
            editor = QSpinBox()
            editor.setRange(0, 1000)
            editor.setValue(int(current_value))
            editor.valueChanged.connect(lambda value, k=key, m=module_name: self.on_setting_changed(m, k, value))
        elif key == 'top_p':
            # 对于 Top P，使用 QDoubleSpinBox
            editor = QDoubleSpinBox()
            editor.setRange(0.0, 1.0)
            editor.setSingleStep(0.1)
            editor.setValue(float(current_value))
            editor.valueChanged.connect(lambda value, k=key, m=module_name: self.on_setting_changed(m, k, value))
        elif key == 'num_thread':
            # 对于 Num Thread，设置合理的范围
            editor = QSpinBox()
            editor.setRange(1, 32)  # 最大 32 线程
            editor.setValue(int(current_value))
            editor.valueChanged.connect(lambda value, k=key, m=module_name: self.on_setting_changed(m, k, value))
        else:
            # 其他数字类型设置项，设置一个默认的较大范围
            editor = QSpinBox()
            editor.setRange(0, 1000)  # 默认最大 1000
            editor.setValue(int(current_value))
            editor.valueChanged.connect(lambda value, k=key, m=module_name: self.on_setting_changed(m, k, value))
        
        return editor
    
    def _add_save_button(self):
        """
        添加保存按钮
        """
        save_button = QPushButton("保存设置")
        save_button.clicked.connect(self.save_settings)
        self.settings_layout.addWidget(save_button)
    
    def on_setting_changed(self, module, key, value):
        """
        当设置项值变化时
        
        参数:
            module (str): 模块名称
            key (str): 设置项键名
            value: 新值
        """
        try:
            self.settings_manager.set(f"{module}.{key}", value)
        except Exception as e:
            QMessageBox.warning(self, "错误", f"设置失败: {e}")
    
    def save_settings(self):
        """
        保存设置
        """
        try:
            # 检查是否有自定义组件
            if hasattr(self, 'current_custom_widget') and self.current_custom_widget and hasattr(self.current_custom_widget, 'save_settings'):
                self.current_custom_widget.save_settings()
            # 保存配置到文件
            self.settings_manager.save_config()
            QMessageBox.information(self, "成功", "设置已保存")
        except Exception as e:
            QMessageBox.warning(self, "错误", f"保存失败: {e}")
