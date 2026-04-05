from PyQt5.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QTabWidget, 
                             QWidget, QLabel, QSpinBox, QDoubleSpinBox, QLineEdit, QComboBox, 
                             QPushButton, QFormLayout, QMessageBox, QScrollArea,
                             QFrame, QGridLayout, QGroupBox, QRadioButton, QButtonGroup,
                             QListWidget, QListWidgetItem, QSplitter, QTextEdit)
from PyQt5.QtCore import Qt, QPropertyAnimation, QEasingCurve, pyqtProperty, QSize
from PyQt5.QtGui import QFont, QColor, QPalette
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
from BookItem.settings_manager import SettingsManager


def debug_log(message):
    print(f"[DEBUG] {message}")
    sys.stdout.flush()


class AnimatedWidget(QWidget):
    """支持动画效果的基类"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self._opacity = 1.0
    
    def get_opacity(self):
        return self._opacity
    
    def set_opacity(self, opacity):
        self._opacity = opacity
        self.update()
    
    opacity = pyqtProperty(float, get_opacity, set_opacity)


class SettingsWidget(QWidget):
    """
    设置组件类
    
    该类提供完整的应用程序设置界面，包括字体设置、API配置、翻译网站选择和Ollama配置。
    """
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.settings_manager = SettingsManager()
        self.original_config = self.settings_manager.get()
        self.prompts = []
        self.current_prompt_index = -1
        self.default_prompt_index = 0
        self._init_ui()
        self._load_settings()
    
    def _init_ui(self):
        layout = QVBoxLayout()
        layout.setSpacing(16)
        layout.setContentsMargins(24, 24, 24, 24)
        self.setLayout(layout)
        
        self.tab_widget = QTabWidget()
        self.tab_widget.setTabPosition(QTabWidget.North)
        layout.addWidget(self.tab_widget, 1)
        
        self._create_font_tab()
        self._create_api_tab()
        self._create_translation_tab()
        self._create_ollama_tab()
    
    def _create_font_tab(self):
        font_widget = QWidget()
        font_layout = QVBoxLayout()
        font_layout.setSpacing(20)
        font_layout.setContentsMargins(20, 20, 20, 20)
        font_widget.setLayout(font_layout)
        
        font_group = QGroupBox("字体设置")
        font_group_layout = QFormLayout()
        font_group_layout.setSpacing(16)
        font_group_layout.setContentsMargins(20, 20, 20, 20)
        font_group.setLayout(font_group_layout)
        
        self.font_size_spinbox = QSpinBox()
        self.font_size_spinbox.setRange(8, 72)
        self.font_size_spinbox.setSingleStep(1)
        self.font_size_spinbox.setSuffix(" 号")
        self.font_size_spinbox.setMinimumWidth(150)
        font_group_layout.addRow("字号:", self.font_size_spinbox)
        
        font_preview_label = QLabel("预览：这是字体预览文字")
        font_preview_label.setStyleSheet("""
            QLabel {
                background-color: #f5f5f5;
                border: 1px dashed #bdbdbd;
                border-radius: 6px;
                padding: 16px;
                margin-top: 8px;
                color: #333333;
            }
        """)
        font_group_layout.addRow("", font_preview_label)
        
        self.font_size_spinbox.valueChanged.connect(
            lambda size: self._update_font_preview(font_preview_label, size)
        )
        
        font_layout.addWidget(font_group)
        font_layout.addStretch()
        
        self.tab_widget.addTab(font_widget, "📝 字体设置")
    
    def _update_font_preview(self, label, size):
        font = QFont()
        font.setPointSize(size)
        label.setFont(font)
    
    def _create_api_tab(self):
        api_widget = QWidget()
        api_layout = QVBoxLayout()
        api_layout.setSpacing(20)
        api_layout.setContentsMargins(20, 20, 20, 20)
        api_widget.setLayout(api_layout)
        
        api_group = QGroupBox("API 配置")
        api_group_layout = QFormLayout()
        api_group_layout.setSpacing(16)
        api_group_layout.setContentsMargins(20, 20, 20, 20)
        api_group.setLayout(api_group_layout)
        
        self.api_url_edit = QLineEdit()
        self.api_url_edit.setPlaceholderText("https://api.example.com")
        self.api_url_edit.setMinimumWidth(400)
        api_group_layout.addRow("API URL:", self.api_url_edit)
        
        self.api_timeout_spinbox = QSpinBox()
        self.api_timeout_spinbox.setRange(1, 300)
        self.api_timeout_spinbox.setSingleStep(5)
        self.api_timeout_spinbox.setSuffix(" 秒")
        self.api_timeout_spinbox.setMinimumWidth(150)
        api_group_layout.addRow("超时时间:", self.api_timeout_spinbox)
        
        api_layout.addWidget(api_group)
        api_layout.addStretch()
        
        self.tab_widget.addTab(api_widget, "🔌 API 配置")
    
    def _create_translation_tab(self):
        translation_widget = QWidget()
        translation_layout = QVBoxLayout()
        translation_layout.setSpacing(20)
        translation_layout.setContentsMargins(20, 20, 20, 20)
        translation_widget.setLayout(translation_layout)
        
        translation_group = QGroupBox("翻译源选择")
        translation_group_layout = QVBoxLayout()
        translation_group_layout.setSpacing(16)
        translation_group_layout.setContentsMargins(20, 20, 20, 20)
        translation_group.setLayout(translation_group_layout)
        
        self.translation_button_group = QButtonGroup()
        translation_options = [
            ("Google 翻译", "https://translate.google.com"),
            ("Bing 翻译", "https://www.bing.com/translator"),
            ("百度翻译", "https://fanyi.baidu.com"),
            ("DeepL 翻译", "https://translate.deepl.com"),
            ("自定义", "custom")
        ]
        
        self.translation_custom_edit = QLineEdit()
        self.translation_custom_edit.setPlaceholderText("输入自定义翻译网站URL")
        self.translation_custom_edit.setEnabled(False)
        
        for i, (name, url) in enumerate(translation_options):
            radio = QRadioButton(name)
            radio.setProperty("url", url)
            self.translation_button_group.addButton(radio, i)
            translation_group_layout.addWidget(radio)
            
            if name == "自定义":
                translation_group_layout.addWidget(self.translation_custom_edit)
                radio.toggled.connect(
                    lambda checked: self.translation_custom_edit.setEnabled(checked)
                )
        
        translation_layout.addWidget(translation_group)
        translation_layout.addStretch()
        
        self.tab_widget.addTab(translation_widget, "🌐 翻译网站")
    
    def _create_ollama_tab(self):
        ollama_widget = QWidget()
        ollama_layout = QVBoxLayout()
        ollama_layout.setSpacing(20)
        ollama_layout.setContentsMargins(20, 20, 20, 20)
        ollama_widget.setLayout(ollama_layout)
        
        splitter = QSplitter(Qt.Vertical)
        
        top_widget = QWidget()
        top_layout = QVBoxLayout()
        top_layout.setSpacing(16)
        top_layout.setContentsMargins(0, 0, 0, 0)
        top_widget.setLayout(top_layout)
        
        connection_group = QGroupBox("Ollama 连接设置")
        connection_layout = QFormLayout()
        connection_layout.setSpacing(16)
        connection_layout.setContentsMargins(20, 20, 20, 20)
        connection_group.setLayout(connection_layout)
        
        self.ollama_url_edit = QLineEdit()
        self.ollama_url_edit.setPlaceholderText("http://localhost:11434")
        self.ollama_url_edit.setMinimumWidth(400)
        connection_layout.addRow("Ollama 地址:", self.ollama_url_edit)
        
        get_models_button = QPushButton("🔄 获取模型列表")
        get_models_button.setObjectName("secondary")
        get_models_button.clicked.connect(self._get_ollama_models)
        connection_layout.addRow("", get_models_button)
        
        top_layout.addWidget(connection_group)
        
        model_group = QGroupBox("模型配置")
        model_layout = QFormLayout()
        model_layout.setSpacing(16)
        model_layout.setContentsMargins(20, 20, 20, 20)
        model_group.setLayout(model_layout)
        
        self.ollama_model_combo = QComboBox()
        self.ollama_model_combo.setEditable(True)
        self.ollama_model_combo.setMinimumWidth(300)
        model_layout.addRow("模型:", self.ollama_model_combo)
        
        self.ollama_temperature_spinbox = QDoubleSpinBox()
        self.ollama_temperature_spinbox.setRange(0.0, 2.0)
        self.ollama_temperature_spinbox.setSingleStep(0.1)
        self.ollama_temperature_spinbox.setDecimals(2)
        self.ollama_temperature_spinbox.setMinimumWidth(150)
        model_layout.addRow("温度 (Temperature):", self.ollama_temperature_spinbox)
        
        self.ollama_max_tokens_spinbox = QSpinBox()
        self.ollama_max_tokens_spinbox.setRange(1, 32768)
        self.ollama_max_tokens_spinbox.setSingleStep(256)
        self.ollama_max_tokens_spinbox.setMinimumWidth(150)
        model_layout.addRow("最大 Token 数:", self.ollama_max_tokens_spinbox)
        
        top_layout.addWidget(model_group)
        
        bottom_widget = QWidget()
        bottom_layout = QVBoxLayout()
        bottom_layout.setSpacing(16)
        bottom_layout.setContentsMargins(0, 0, 0, 0)
        bottom_widget.setLayout(bottom_layout)
        
        prompt_group = QGroupBox("💡 提示词管理")
        prompt_group_layout = QVBoxLayout()
        prompt_group_layout.setSpacing(12)
        prompt_group_layout.setContentsMargins(16, 16, 16, 16)
        prompt_group.setLayout(prompt_group_layout)
        
        prompt_splitter = QSplitter(Qt.Horizontal)
        
        left_widget = QWidget()
        left_layout = QVBoxLayout()
        left_layout.setSpacing(8)
        left_layout.setContentsMargins(0, 0, 0, 0)
        left_widget.setLayout(left_layout)
        
        self.prompt_list = QListWidget()
        self.prompt_list.setMinimumWidth(200)
        self.prompt_list.currentRowChanged.connect(self._on_prompt_selected)
        left_layout.addWidget(QLabel("提示词列表："))
        left_layout.addWidget(self.prompt_list, 1)
        
        prompt_btn_layout = QHBoxLayout()
        prompt_btn_layout.setSpacing(8)
        
        add_prompt_btn = QPushButton("➕ 新增")
        add_prompt_btn.setObjectName("secondary")
        add_prompt_btn.clicked.connect(self._add_prompt)
        prompt_btn_layout.addWidget(add_prompt_btn)
        
        delete_prompt_btn = QPushButton("🗑️ 删除")
        delete_prompt_btn.setObjectName("danger")
        delete_prompt_btn.clicked.connect(self._delete_prompt)
        prompt_btn_layout.addWidget(delete_prompt_btn)
        
        set_default_btn = QPushButton("⭐ 设为默认")
        set_default_btn.setObjectName("success")
        set_default_btn.clicked.connect(self._set_default_prompt)
        prompt_btn_layout.addWidget(set_default_btn)
        
        left_layout.addLayout(prompt_btn_layout)
        
        right_widget = QWidget()
        right_layout = QVBoxLayout()
        right_layout.setSpacing(12)
        right_layout.setContentsMargins(0, 0, 0, 0)
        right_widget.setLayout(right_layout)
        
        self.prompt_name_edit = QLineEdit()
        self.prompt_name_edit.setPlaceholderText("输入提示词名称...")
        right_layout.addWidget(QLabel("名称："))
        right_layout.addWidget(self.prompt_name_edit)
        
        self.prompt_content_edit = QTextEdit()
        self.prompt_content_edit.setPlaceholderText("输入提示词内容...")
        self.prompt_content_edit.setMinimumHeight(150)
        right_layout.addWidget(QLabel("内容："))
        right_layout.addWidget(self.prompt_content_edit, 1)
        
        save_prompt_btn = QPushButton("💾 保存提示词")
        save_prompt_btn.clicked.connect(self._save_current_prompt)
        right_layout.addWidget(save_prompt_btn)
        
        prompt_splitter.addWidget(left_widget)
        prompt_splitter.addWidget(right_widget)
        prompt_splitter.setStretchFactor(0, 1)
        prompt_splitter.setStretchFactor(1, 2)
        
        prompt_group_layout.addWidget(prompt_splitter)
        
        bottom_layout.addWidget(prompt_group)
        
        splitter.addWidget(top_widget)
        splitter.addWidget(bottom_widget)
        splitter.setStretchFactor(0, 1)
        splitter.setStretchFactor(1, 2)
        
        ollama_layout.addWidget(splitter)
        
        self.tab_widget.addTab(ollama_widget, "🤖 Ollama 配置")
    
    def _create_buttons(self, layout):
        button_layout = QHBoxLayout()
        button_layout.setSpacing(12)
        
        save_button = QPushButton("💾 保存")
        save_button.setObjectName("success")
        save_button.clicked.connect(self._save_settings)
        button_layout.addWidget(save_button)
        
        cancel_button = QPushButton("❌ 取消")
        cancel_button.setObjectName("secondary")
        cancel_button.clicked.connect(self._cancel)
        button_layout.addWidget(cancel_button)
        
        reset_button = QPushButton("🔄 重置默认")
        reset_button.setObjectName("danger")
        reset_button.clicked.connect(self._reset_to_defaults)
        button_layout.addWidget(reset_button)
        
        button_layout.addStretch()
        layout.addLayout(button_layout)
    
    def _load_settings(self):
        try:
            self.font_size_spinbox.setValue(int(self.settings_manager.get('font.size')))
            self.api_url_edit.setText(self.settings_manager.get('api.base_url'))
            self.api_timeout_spinbox.setValue(int(self.settings_manager.get('api.timeout')))
            
            current_translation_url = self.settings_manager.get('translation.website')
            found = False
            for button in self.translation_button_group.buttons():
                url = button.property("url")
                if url == current_translation_url:
                    button.setChecked(True)
                    found = True
                    break
            if not found:
                custom_button = self.translation_button_group.button(4)
                if custom_button:
                    custom_button.setChecked(True)
                    self.translation_custom_edit.setText(current_translation_url)
            
            self.ollama_url_edit.setText(self.settings_manager.get('ollama.base_url'))
            self.ollama_model_combo.clear()
            self.ollama_model_combo.addItem(self.settings_manager.get('ollama.model'))
            self.ollama_model_combo.setCurrentText(self.settings_manager.get('ollama.model'))
            
            temperature = float(self.settings_manager.get('ollama.temperature'))
            self.ollama_temperature_spinbox.setValue(temperature)
            self.ollama_max_tokens_spinbox.setValue(int(self.settings_manager.get('ollama.max_tokens')))
            
            self.prompts = self.settings_manager.get('ollama.prompts', [])
            self.default_prompt_index = int(self.settings_manager.get('ollama.default_prompt', 0))
            self._refresh_prompt_list()
            
            if self.prompts:
                self.prompt_list.setCurrentRow(0)
        except Exception as e:
            debug_log(f"加载设置失败: {e}")
            import traceback
            traceback.print_exc()
    
    def _refresh_prompt_list(self):
        self.prompt_list.clear()
        for i, prompt in enumerate(self.prompts):
            item_text = prompt.get('name', '未命名')
            if i == self.default_prompt_index:
                item_text += " ⭐"
            self.prompt_list.addItem(item_text)
    
    def _on_prompt_selected(self, index):
        self.current_prompt_index = index
        if 0 <= index < len(self.prompts):
            prompt = self.prompts[index]
            self.prompt_name_edit.setText(prompt.get('name', ''))
            self.prompt_content_edit.setPlainText(prompt.get('content', ''))
    
    def _add_prompt(self):
        new_prompt = {
            "name": "新提示词",
            "content": "请输入提示词内容..."
        }
        self.prompts.append(new_prompt)
        self._refresh_prompt_list()
        self.prompt_list.setCurrentRow(len(self.prompts) - 1)
    
    def _delete_prompt(self):
        if 0 <= self.current_prompt_index < len(self.prompts):
            if len(self.prompts) <= 1:
                QMessageBox.warning(self, "提示", "至少需要保留一个提示词！")
                return
            
            reply = QMessageBox.question(
                self,
                "确认删除",
                f"确定要删除提示词 \"{self.prompts[self.current_prompt_index].get('name', '')}\" 吗？",
                QMessageBox.Yes | QMessageBox.No,
                QMessageBox.No
            )
            
            if reply == QMessageBox.Yes:
                del self.prompts[self.current_prompt_index]
                if self.default_prompt_index >= len(self.prompts):
                    self.default_prompt_index = max(0, len(self.prompts) - 1)
                self._refresh_prompt_list()
                if self.prompts:
                    self.prompt_list.setCurrentRow(min(self.current_prompt_index, len(self.prompts) - 1))
    
    def _set_default_prompt(self):
        if 0 <= self.current_prompt_index < len(self.prompts):
            self.default_prompt_index = self.current_prompt_index
            self._refresh_prompt_list()
            self.prompt_list.setCurrentRow(self.current_prompt_index)
            QMessageBox.information(self, "成功", "默认提示词已设置！")
    
    def _save_current_prompt(self):
        if 0 <= self.current_prompt_index < len(self.prompts):
            name = self.prompt_name_edit.text().strip()
            content = self.prompt_content_edit.toPlainText().strip()
            
            if not name:
                QMessageBox.warning(self, "提示", "请输入提示词名称！")
                return
            
            self.prompts[self.current_prompt_index]['name'] = name
            self.prompts[self.current_prompt_index]['content'] = content
            self._refresh_prompt_list()
            self.prompt_list.setCurrentRow(self.current_prompt_index)
            QMessageBox.information(self, "成功", "提示词已保存！")
    
    def _save_settings(self):
        try:
            self.settings_manager.set('font.size', int(self.font_size_spinbox.value()))
            self.settings_manager.set('api.base_url', self.api_url_edit.text())
            self.settings_manager.set('api.timeout', int(self.api_timeout_spinbox.value()))
            
            selected_button = self.translation_button_group.checkedButton()
            if selected_button:
                url = selected_button.property("url")
                if url == "custom":
                    url = self.translation_custom_edit.text()
                self.settings_manager.set('translation.website', url)
            
            self.settings_manager.set('ollama.base_url', self.ollama_url_edit.text())
            self.settings_manager.set('ollama.model', self.ollama_model_combo.currentText())
            temperature = float(self.ollama_temperature_spinbox.value())
            self.settings_manager.set('ollama.temperature', temperature)
            self.settings_manager.set('ollama.max_tokens', int(self.ollama_max_tokens_spinbox.value()))
            self.settings_manager.set('ollama.prompts', self.prompts)
            self.settings_manager.set('ollama.default_prompt', self.default_prompt_index)
            
            if self.settings_manager.save_config():
                QMessageBox.information(self, "成功", "设置保存成功！")
                return True
            else:
                QMessageBox.warning(self, "失败", "设置保存失败！")
                return False
        except Exception as e:
            QMessageBox.critical(self, "错误", f"保存设置时出错: {str(e)}")
            debug_log(f"保存设置失败: {e}")
            import traceback
            traceback.print_exc()
            return False
    
    def _cancel(self):
        pass
    
    def _reset_to_defaults(self):
        reply = QMessageBox.question(
            self, 
            "确认重置", 
            "确定要重置所有设置为默认值吗？",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            self.settings_manager.reset_to_defaults()
            self._load_settings()
            QMessageBox.information(self, "成功", "设置已重置为默认值！")
    
    def _get_ollama_models(self):
        try:
            base_url = self.ollama_url_edit.text() or None
            models = self.settings_manager.get_ollama_models(base_url)
            
            if models:
                current_model = self.ollama_model_combo.currentText()
                self.ollama_model_combo.clear()
                self.ollama_model_combo.addItems(models)
                
                if current_model in models:
                    self.ollama_model_combo.setCurrentText(current_model)
                
                QMessageBox.information(self, "成功", f"成功获取 {len(models)} 个模型！")
            else:
                QMessageBox.warning(self, "失败", "未能获取到模型列表，请检查Ollama服务是否正常运行。")
        except Exception as e:
            QMessageBox.critical(self, "错误", f"获取模型列表时出错: {str(e)}")
            debug_log(f"获取Ollama模型列表失败: {e}")
            import traceback
            traceback.print_exc()
    
    def has_unsaved_changes(self):
        """检查是否有未保存的修改"""
        try:
            current_config = {}
            
            current_config['font.size'] = int(self.font_size_spinbox.value())
            current_config['api.base_url'] = self.api_url_edit.text()
            current_config['api.timeout'] = int(self.api_timeout_spinbox.value())
            
            selected_button = self.translation_button_group.checkedButton()
            if selected_button:
                url = selected_button.property("url")
                if url == "custom":
                    url = self.translation_custom_edit.text()
                current_config['translation.website'] = url
            
            current_config['ollama.base_url'] = self.ollama_url_edit.text()
            current_config['ollama.model'] = self.ollama_model_combo.currentText()
            current_config['ollama.temperature'] = float(self.ollama_temperature_spinbox.value())
            current_config['ollama.max_tokens'] = int(self.ollama_max_tokens_spinbox.value())
            current_config['ollama.prompts'] = self.prompts
            current_config['ollama.default_prompt'] = self.default_prompt_index
            
            for key, value in current_config.items():
                key_parts = key.split('.')
                orig_value = self.original_config
                for part in key_parts:
                    orig_value = orig_value.get(part)
                if orig_value != value:
                    return True
            
            return False
        except Exception:
            return True


class SettingsDialog(QDialog):
    """
    现代化设置对话框类（兼容层）
    
    该类提供完整的应用程序设置界面，包括字体设置、API配置、翻译网站选择和Ollama配置。
    采用现代化的视觉设计和流畅的交互体验。
    
    注意：这是一个兼容层，实际功能由 SettingsWidget 实现。
    """
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.settings_widget = None
        self.setWindowTitle("设置")
        self.setMinimumSize(900, 650)
        self._apply_modern_style()
        self._init_ui()
    
    def _apply_modern_style(self):
        """应用现代化样式"""
        self.setStyleSheet("""
            QDialog {
                background-color: #f5f5f5;
            }
            QTabWidget::pane {
                border: 1px solid #d0d0d0;
                background-color: #ffffff;
                border-radius: 8px;
            }
            QTabBar::tab {
                background-color: #e8e8e8;
                color: #505050;
                padding: 12px 24px;
                border-top-left-radius: 8px;
                border-top-right-radius: 8px;
                margin-right: 4px;
                font-size: 14px;
            }
            QTabBar::tab:selected {
                background-color: #2196F3;
                color: #ffffff;
            }
            QTabBar::tab:hover:!selected {
                background-color: #d0d0d0;
            }
            QGroupBox {
                border: 1px solid #e0e0e0;
                border-radius: 8px;
                margin-top: 16px;
                padding-top: 12px;
                font-weight: bold;
                color: #333333;
                background-color: #fafafa;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 16px;
                padding: 0 8px;
            }
            QLabel {
                color: #333333;
                font-size: 14px;
            }
            QLineEdit, QTextEdit {
                border: 2px solid #e0e0e0;
                border-radius: 6px;
                padding: 8px 12px;
                background-color: #ffffff;
                color: #333333;
                font-size: 14px;
            }
            QLineEdit:focus, QTextEdit:focus {
                border: 2px solid #2196F3;
            }
            QSpinBox, QDoubleSpinBox {
                border: 2px solid #e0e0e0;
                border-radius: 6px;
                padding: 6px 12px;
                background-color: #ffffff;
                color: #333333;
                font-size: 14px;
                min-height: 24px;
            }
            QSpinBox:focus, QDoubleSpinBox:focus {
                border: 2px solid #2196F3;
            }
            QComboBox {
                border: 2px solid #e0e0e0;
                border-radius: 6px;
                padding: 6px 12px;
                background-color: #ffffff;
                color: #333333;
                font-size: 14px;
                min-height: 24px;
            }
            QComboBox:focus {
                border: 2px solid #2196F3;
            }
            QComboBox::drop-down {
                border: none;
                width: 30px;
            }
            QComboBox::down-arrow {
                image: none;
                border-left: 5px solid transparent;
                border-right: 5px solid transparent;
                border-top: 5px solid #666666;
                margin-right: 8px;
            }
            QListWidget {
                border: 2px solid #e0e0e0;
                border-radius: 6px;
                background-color: #ffffff;
                color: #333333;
                font-size: 14px;
            }
            QListWidget::item {
                padding: 8px 12px;
                border-bottom: 1px solid #f0f0f0;
            }
            QListWidget::item:selected {
                background-color: #2196F3;
                color: #ffffff;
            }
            QListWidget::item:hover:!selected {
                background-color: #e3f2fd;
            }
            QPushButton {
                background-color: #2196F3;
                color: #ffffff;
                border: none;
                border-radius: 6px;
                padding: 10px 24px;
                font-size: 14px;
                font-weight: 500;
                min-width: 100px;
            }
            QPushButton:hover {
                background-color: #1976D2;
            }
            QPushButton:pressed {
                background-color: #1565C0;
            }
            QPushButton#secondary {
                background-color: #757575;
            }
            QPushButton#secondary:hover {
                background-color: #616161;
            }
            QPushButton#danger {
                background-color: #f44336;
            }
            QPushButton#danger:hover {
                background-color: #d32f2f;
            }
            QPushButton#success {
                background-color: #4CAF50;
            }
            QPushButton#success:hover {
                background-color: #388E3C;
            }
            QRadioButton {
                color: #333333;
                font-size: 14px;
                spacing: 8px;
            }
            QRadioButton::indicator {
                width: 20px;
                height: 20px;
                border: 2px solid #bdbdbd;
                border-radius: 10px;
                background-color: #ffffff;
            }
            QRadioButton::indicator:checked {
                border: 2px solid #2196F3;
                background-color: #2196F3;
            }
            QRadioButton::indicator::checked {
                width: 8px;
                height: 8px;
                border-radius: 4px;
                background-color: #ffffff;
                margin: 4px;
            }
        """)
    
    def _init_ui(self):
        layout = QVBoxLayout()
        layout.setSpacing(16)
        layout.setContentsMargins(24, 24, 24, 24)
        self.setLayout(layout)
        
        self.settings_widget = SettingsWidget(self)
        layout.addWidget(self.settings_widget, 1)
        
        self._create_buttons(layout)
    
    def _create_buttons(self, layout):
        button_layout = QHBoxLayout()
        button_layout.setSpacing(12)
        
        save_button = QPushButton("💾 保存")
        save_button.setObjectName("success")
        save_button.clicked.connect(self._save_settings)
        button_layout.addWidget(save_button)
        
        cancel_button = QPushButton("❌ 取消")
        cancel_button.setObjectName("secondary")
        cancel_button.clicked.connect(self._cancel)
        button_layout.addWidget(cancel_button)
        
        reset_button = QPushButton("🔄 重置默认")
        reset_button.setObjectName("danger")
        reset_button.clicked.connect(self._reset_to_defaults)
        button_layout.addWidget(reset_button)
        
        button_layout.addStretch()
        layout.addLayout(button_layout)
    
    def _load_settings(self):
        self.settings_widget._load_settings()
    
    def _save_settings(self):
        if self.settings_widget._save_settings():
            self.accept()
    
    def _cancel(self):
        self.settings_widget._cancel()
        self.reject()
    
    def _reset_to_defaults(self):
        self.settings_widget._reset_to_defaults()
    
    def has_unsaved_changes(self):
        return self.settings_widget.has_unsaved_changes()
