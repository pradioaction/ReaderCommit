from PyQt5.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QTreeWidget, 
                             QTreeWidgetItem, QWidget, QLineEdit, QLabel,
                             QPushButton, QSplitter, QScrollArea, QGroupBox,
                             QFormLayout, QSpinBox, QCheckBox, QComboBox, QMessageBox)
from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5.QtGui import QFont, QIcon, QPalette, QColor
import sys
import os
import json

from BookItem.settings_manager import SettingsManager

def debug_log(message):
    print(f"[DEBUG] {message}")
    sys.stdout.flush()


class VSCodeStyleSettingsDialog(QDialog):
    """VSCode风格的设置对话框"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.settings_manager = SettingsManager()
        self.original_config = self.settings_manager.get()
        self.setWindowTitle("设置")
        self.setMinimumSize(1000, 700)
        self._apply_vscode_style()
        self._init_ui()
        
    def _apply_vscode_style(self):
        """应用VSCode风格样式"""
        self.setStyleSheet("""
            QDialog {
                background-color: #f5f5f5;
            }
            QTreeWidget {
                background-color: #ffffff;
                border: none;
                font-size: 14px;
            }
            QTreeWidget::item {
                height: 32px;
                padding-left: 8px;
            }
            QTreeWidget::item:selected {
                background-color: #e3f2fd;
                color: #1976D2;
            }
            QTreeWidget::item:hover {
                background-color: #f5f5f5;
            }
            QLineEdit {
                border: 1px solid #e0e0e0;
                border-radius: 4px;
                padding: 6px 12px;
                font-size: 14px;
                background-color: #ffffff;
            }
            QLineEdit:focus {
                border: 1px solid #2196F3;
            }
            QScrollArea {
                border: none;
            }
            QGroupBox {
                border: 1px solid #e0e0e0;
                border-radius: 6px;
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
            QPushButton {
                background-color: #2196F3;
                color: #ffffff;
                border: none;
                border-radius: 4px;
                padding: 8px 16px;
                font-size: 14px;
            }
            QPushButton:hover {
                background-color: #1976D2;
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
            QLabel {
                color: #333333;
                font-size: 14px;
            }
            QSpinBox, QComboBox {
                border: 1px solid #e0e0e0;
                border-radius: 4px;
                padding: 6px 12px;
                font-size: 14px;
                background-color: #ffffff;
            }
            QSpinBox:focus, QComboBox:focus {
                border: 1px solid #2196F3;
            }
            QCheckBox {
                color: #333333;
                font-size: 14px;
            }
        """)
    
    def _init_ui(self):
        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(0, 0, 0, 0)
        self.setLayout(main_layout)
        
        # 顶部搜索栏
        search_layout = QHBoxLayout()
        search_layout.setContentsMargins(16, 16, 16, 8)
        search_label = QLabel("搜索设置:")
        search_label.setFixedWidth(80)
        self.search_edit = QLineEdit()
        self.search_edit.setPlaceholderText("输入设置名称...")
        self.search_edit.textChanged.connect(self._filter_settings)
        search_layout.addWidget(search_label)
        search_layout.addWidget(self.search_edit)
        main_layout.addLayout(search_layout)
        
        # 主内容区域
        splitter = QSplitter(Qt.Horizontal)
        splitter.setHandleWidth(1)
        
        # 左侧导航树
        self.nav_tree = QTreeWidget()
        self.nav_tree.setHeaderHidden(True)
        self.nav_tree.setMinimumWidth(200)
        self.nav_tree.setMaximumWidth(300)
        self.nav_tree.itemClicked.connect(self._on_nav_item_clicked)
        self._populate_nav_tree()
        splitter.addWidget(self.nav_tree)
        
        # 右侧设置内容
        self.content_widget = QWidget()
        self.content_layout = QVBoxLayout()
        self.content_layout.setContentsMargins(16, 16, 16, 16)
        self.content_widget.setLayout(self.content_layout)
        
        # 滚动区域
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setWidget(self.content_widget)
        splitter.addWidget(scroll_area)
        
        splitter.setStretchFactor(1, 1)
        main_layout.addWidget(splitter, 1)
        
        # 底部按钮
        button_layout = QHBoxLayout()
        button_layout.setContentsMargins(16, 8, 16, 16)
        button_layout.setSpacing(12)
        
        import_button = QPushButton("导入设置")
        import_button.setObjectName("secondary")
        import_button.clicked.connect(self._import_settings)
        button_layout.addWidget(import_button)
        
        export_button = QPushButton("导出设置")
        export_button.setObjectName("secondary")
        export_button.clicked.connect(self._export_settings)
        button_layout.addWidget(export_button)
        
        button_layout.addStretch()
        
        reset_button = QPushButton("重置默认")
        reset_button.setObjectName("danger")
        reset_button.clicked.connect(self._reset_to_defaults)
        button_layout.addWidget(reset_button)
        
        cancel_button = QPushButton("取消")
        cancel_button.setObjectName("secondary")
        cancel_button.clicked.connect(self._cancel)
        button_layout.addWidget(cancel_button)
        
        save_button = QPushButton("保存")
        save_button.clicked.connect(self._save_settings)
        button_layout.addWidget(save_button)
        
        main_layout.addLayout(button_layout)
    
    def _populate_nav_tree(self):
        """填充导航树"""
        categories = {
            "外观": ["字体设置", "主题设置", "界面设置"],
            "编辑器": ["编辑设置", "文件设置", "显示设置"],
            "API": ["API配置", "翻译设置"],
            "Ollama": ["连接设置", "模型设置", "提示词管理"]
        }
        
        for category, subcategories in categories.items():
            category_item = QTreeWidgetItem([category])
            self.nav_tree.addTopLevelItem(category_item)
            
            for subcategory in subcategories:
                subitem = QTreeWidgetItem([subcategory])
                category_item.addChild(subitem)
        
        # 展开所有项
        self.nav_tree.expandAll()
    
    def _on_nav_item_clicked(self, item, column):
        """处理导航项点击"""
        category = item.text(column)
        parent = item.parent()
        
        if parent:
            # 子项
            category_name = parent.text(0)
            self._load_settings_page(category_name, category)
        else:
            # 父项
            self._load_settings_page(category, None)
    
    def _load_settings_page(self, category, subcategory):
        """加载设置页面"""
        # 清空现有内容
        for i in reversed(range(self.content_layout.count())):
            widget = self.content_layout.itemAt(i).widget()
            if widget:
                widget.deleteLater()
        
        # 根据分类加载不同的设置页面
        if category == "外观":
            if subcategory == "字体设置":
                self._create_font_settings()
            elif subcategory == "主题设置":
                self._create_theme_settings()
            elif subcategory == "界面设置":
                self._create_interface_settings()
        elif category == "编辑器":
            if subcategory == "编辑设置":
                self._create_editor_settings()
            elif subcategory == "文件设置":
                self._create_file_settings()
            elif subcategory == "显示设置":
                self._create_display_settings()
        elif category == "API":
            if subcategory == "API配置":
                self._create_api_settings()
            elif subcategory == "翻译设置":
                self._create_translation_settings()
        elif category == "Ollama":
            if subcategory == "连接设置":
                self._create_ollama_connection_settings()
            elif subcategory == "模型设置":
                self._create_ollama_model_settings()
            elif subcategory == "提示词管理":
                self._create_ollama_prompt_settings()
    
    def _create_font_settings(self):
        """创建字体设置页面"""
        group = QGroupBox("字体设置")
        layout = QFormLayout()
        
        self.font_size_spinbox = QSpinBox()
        self.font_size_spinbox.setRange(8, 72)
        self.font_size_spinbox.setValue(self.settings_manager.get('font.size'))
        layout.addRow("字体大小:", self.font_size_spinbox)
        
        self.font_family_combo = QComboBox()
        self.font_family_combo.addItems(["Arial", "Times New Roman", "Microsoft YaHei", "SimSun"])
        font_family = self.settings_manager.get('font.family', 'Arial')
        if font_family in [self.font_family_combo.itemText(i) for i in range(self.font_family_combo.count())]:
            self.font_family_combo.setCurrentText(font_family)
        layout.addRow("字体:", self.font_family_combo)
        
        self.font_bold_checkbox = QCheckBox()
        self.font_bold_checkbox.setChecked(self.settings_manager.get('font.bold', False))
        layout.addRow("粗体:", self.font_bold_checkbox)
        
        self.font_italic_checkbox = QCheckBox()
        self.font_italic_checkbox.setChecked(self.settings_manager.get('font.italic', False))
        layout.addRow("斜体:", self.font_italic_checkbox)
        
        group.setLayout(layout)
        self.content_layout.addWidget(group)
    
    def _create_theme_settings(self):
        """创建主题设置页面"""
        group = QGroupBox("主题设置")
        layout = QFormLayout()
        
        self.theme_combo = QComboBox()
        self.theme_combo.addItems(["浅色", "深色", "系统默认"])
        theme = self.settings_manager.get('appearance.theme', 'light')
        theme_map = {'light': '浅色', 'dark': '深色', 'system': '系统默认'}
        if theme in theme_map:
            self.theme_combo.setCurrentText(theme_map[theme])
        layout.addRow("主题:", self.theme_combo)
        
        self.language_combo = QComboBox()
        self.language_combo.addItems(["简体中文", "English"])
        language = self.settings_manager.get('appearance.language', 'zh_CN')
        lang_map = {'zh_CN': '简体中文', 'en_US': 'English'}
        if language in lang_map:
            self.language_combo.setCurrentText(lang_map[language])
        layout.addRow("语言:", self.language_combo)
        
        group.setLayout(layout)
        self.content_layout.addWidget(group)
    
    def _create_interface_settings(self):
        """创建界面设置页面"""
        group = QGroupBox("界面设置")
        layout = QFormLayout()
        
        self.compact_mode_checkbox = QCheckBox()
        self.compact_mode_checkbox.setChecked(self.settings_manager.get('appearance.compact_mode', False))
        layout.addRow("紧凑模式:", self.compact_mode_checkbox)
        
        group.setLayout(layout)
        self.content_layout.addWidget(group)
    
    def _create_editor_settings(self):
        """创建编辑器设置页面"""
        group = QGroupBox("编辑设置")
        layout = QFormLayout()
        
        self.line_numbers_checkbox = QCheckBox()
        self.line_numbers_checkbox.setChecked(self.settings_manager.get('editor.line_numbers', True))
        layout.addRow("显示行号:", self.line_numbers_checkbox)
        
        self.word_wrap_checkbox = QCheckBox()
        self.word_wrap_checkbox.setChecked(self.settings_manager.get('editor.word_wrap', True))
        layout.addRow("自动换行:", self.word_wrap_checkbox)
        
        self.auto_indent_checkbox = QCheckBox()
        self.auto_indent_checkbox.setChecked(self.settings_manager.get('editor.auto_indent', True))
        layout.addRow("自动缩进:", self.auto_indent_checkbox)
        
        self.tab_size_spinbox = QSpinBox()
        self.tab_size_spinbox.setRange(1, 8)
        self.tab_size_spinbox.setValue(self.settings_manager.get('editor.tab_size', 4))
        layout.addRow("Tab大小:", self.tab_size_spinbox)
        
        group.setLayout(layout)
        self.content_layout.addWidget(group)
    
    def _create_file_settings(self):
        """创建文件设置页面"""
        group = QGroupBox("文件设置")
        layout = QFormLayout()
        
        self.max_files_spinbox = QSpinBox()
        self.max_files_spinbox.setRange(1, 50)
        self.max_files_spinbox.setValue(self.settings_manager.get('file.max_files'))
        layout.addRow("最大文件数:", self.max_files_spinbox)
        
        self.max_file_size_spinbox = QSpinBox()
        self.max_file_size_spinbox.setRange(1, 50)
        self.max_file_size_spinbox.setSuffix(" MB")
        max_size_mb = self.settings_manager.get('file.max_file_size') / 1024 / 1024
        self.max_file_size_spinbox.setValue(int(max_size_mb))
        layout.addRow("最大文件大小:", self.max_file_size_spinbox)
        
        group.setLayout(layout)
        self.content_layout.addWidget(group)
    
    def _create_display_settings(self):
        """创建显示设置页面"""
        group = QGroupBox("显示设置")
        layout = QFormLayout()
        
        # 这里可以添加更多显示相关的设置
        info_label = QLabel("显示设置将在此处添加")
        layout.addRow(info_label)
        
        group.setLayout(layout)
        self.content_layout.addWidget(group)
    
    def _create_api_settings(self):
        """创建API设置页面"""
        group = QGroupBox("API配置")
        layout = QFormLayout()
        
        self.api_url_edit = QLineEdit()
        self.api_url_edit.setText(self.settings_manager.get('api.base_url'))
        layout.addRow("API URL:", self.api_url_edit)
        
        self.api_timeout_spinbox = QSpinBox()
        self.api_timeout_spinbox.setRange(1, 300)
        self.api_timeout_spinbox.setValue(int(self.settings_manager.get('api.timeout')))
        self.api_timeout_spinbox.setSuffix(" 秒")
        layout.addRow("超时时间:", self.api_timeout_spinbox)
        
        group.setLayout(layout)
        self.content_layout.addWidget(group)
    
    def _create_translation_settings(self):
        """创建翻译设置页面"""
        group = QGroupBox("翻译设置")
        layout = QFormLayout()
        
        self.translation_url_edit = QLineEdit()
        self.translation_url_edit.setText(self.settings_manager.get('translation.website'))
        layout.addRow("翻译网站:", self.translation_url_edit)
        
        group.setLayout(layout)
        self.content_layout.addWidget(group)
    
    def _create_ollama_connection_settings(self):
        """创建Ollama连接设置页面"""
        group = QGroupBox("Ollama连接设置")
        layout = QFormLayout()
        
        self.ollama_url_edit = QLineEdit()
        self.ollama_url_edit.setText(self.settings_manager.get('ollama.base_url'))
        layout.addRow("Ollama地址:", self.ollama_url_edit)
        
        get_models_button = QPushButton("获取模型列表")
        get_models_button.clicked.connect(self._get_ollama_models)
        layout.addRow("", get_models_button)
        
        group.setLayout(layout)
        self.content_layout.addWidget(group)
    
    def _create_ollama_model_settings(self):
        """创建Ollama模型设置页面"""
        group = QGroupBox("Ollama模型设置")
        layout = QFormLayout()
        
        self.ollama_model_combo = QComboBox()
        self.ollama_model_combo.addItem(self.settings_manager.get('ollama.model'))
        layout.addRow("模型:", self.ollama_model_combo)
        
        self.ollama_temperature_spinbox = QSpinBox()
        self.ollama_temperature_spinbox.setRange(0, 200)
        self.ollama_temperature_spinbox.setSingleStep(10)
        temperature = self.settings_manager.get('ollama.temperature') * 100
        self.ollama_temperature_spinbox.setValue(int(temperature))
        layout.addRow("温度:", self.ollama_temperature_spinbox)
        
        self.ollama_max_tokens_spinbox = QSpinBox()
        self.ollama_max_tokens_spinbox.setRange(1, 32768)
        self.ollama_max_tokens_spinbox.setSingleStep(256)
        self.ollama_max_tokens_spinbox.setValue(self.settings_manager.get('ollama.max_tokens'))
        layout.addRow("最大Token数:", self.ollama_max_tokens_spinbox)
        
        group.setLayout(layout)
        self.content_layout.addWidget(group)
    
    def _create_ollama_prompt_settings(self):
        """创建Ollama提示词管理页面"""
        # 这里可以添加提示词管理的详细界面
        group = QGroupBox("Ollama提示词管理")
        layout = QFormLayout()
        
        info_label = QLabel("提示词管理功能将在此处添加")
        layout.addRow(info_label)
        
        group.setLayout(layout)
        self.content_layout.addWidget(group)
    
    def _filter_settings(self, text):
        """过滤设置项"""
        # 实现搜索过滤功能
        pass
    
    def _import_settings(self):
        """导入设置"""
        # 实现导入设置功能
        QMessageBox.information(self, "导入设置", "导入设置功能将在后续版本中实现")
    
    def _export_settings(self):
        """导出设置"""
        # 实现导出设置功能
        QMessageBox.information(self, "导出设置", "导出设置功能将在后续版本中实现")
    
    def _reset_to_defaults(self):
        """重置默认设置"""
        reply = QMessageBox.question(
            self, 
            "确认重置", 
            "确定要重置所有设置为默认值吗？",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            self.settings_manager.reset_to_defaults()
            # 重新加载设置
            self._load_current_page()
            QMessageBox.information(self, "成功", "设置已重置为默认值！")
    
    def _cancel(self):
        """取消操作"""
        self.reject()
    
    def _save_settings(self):
        """保存设置"""
        try:
            # 保存字体设置
            self.settings_manager.set('font.size', self.font_size_spinbox.value())
            self.settings_manager.set('font.family', self.font_family_combo.currentText())
            self.settings_manager.set('font.bold', self.font_bold_checkbox.isChecked())
            self.settings_manager.set('font.italic', self.font_italic_checkbox.isChecked())
            
            # 保存外观设置
            theme_map = {'浅色': 'light', '深色': 'dark', '系统默认': 'system'}
            self.settings_manager.set('appearance.theme', theme_map.get(self.theme_combo.currentText(), 'light'))
            
            lang_map = {'简体中文': 'zh_CN', 'English': 'en_US'}
            self.settings_manager.set('appearance.language', lang_map.get(self.language_combo.currentText(), 'zh_CN'))
            
            self.settings_manager.set('appearance.compact_mode', self.compact_mode_checkbox.isChecked())
            
            # 保存编辑器设置
            self.settings_manager.set('editor.line_numbers', self.line_numbers_checkbox.isChecked())
            self.settings_manager.set('editor.word_wrap', self.word_wrap_checkbox.isChecked())
            self.settings_manager.set('editor.auto_indent', self.auto_indent_checkbox.isChecked())
            self.settings_manager.set('editor.tab_size', self.tab_size_spinbox.value())
            
            # 保存文件设置
            self.settings_manager.set('file.max_files', self.max_files_spinbox.value())
            self.settings_manager.set('file.max_file_size', self.max_file_size_spinbox.value() * 1024 * 1024)
            
            # 保存API设置
            self.settings_manager.set('api.base_url', self.api_url_edit.text())
            self.settings_manager.set('api.timeout', self.api_timeout_spinbox.value())
            
            # 保存翻译设置
            self.settings_manager.set('translation.website', self.translation_url_edit.text())
            
            # 保存Ollama设置
            self.settings_manager.set('ollama.base_url', self.ollama_url_edit.text())
            self.settings_manager.set('ollama.model', self.ollama_model_combo.currentText())
            temperature = self.ollama_temperature_spinbox.value() / 100
            self.settings_manager.set('ollama.temperature', temperature)
            self.settings_manager.set('ollama.max_tokens', self.ollama_max_tokens_spinbox.value())
            
            if self.settings_manager.save_config():
                QMessageBox.information(self, "成功", "设置保存成功！")
                self.accept()
            else:
                QMessageBox.warning(self, "失败", "设置保存失败！")
        except Exception as e:
            QMessageBox.critical(self, "错误", f"保存设置时出错: {str(e)}")
            debug_log(f"保存设置失败: {e}")
            import traceback
            traceback.print_exc()
    
    def _load_current_page(self):
        """加载当前页面"""
        current_item = self.nav_tree.currentItem()
        if current_item:
            self._on_nav_item_clicked(current_item, 0)
    
    def _get_ollama_models(self):
        """获取Ollama模型列表"""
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
