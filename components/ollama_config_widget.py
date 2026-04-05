import requests
from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLabel, 
    QComboBox, QGroupBox, QFormLayout, QSpinBox, QDoubleSpinBox, 
    QCheckBox, QLineEdit, QListWidget, QListWidgetItem, QDialog, 
    QDialogButtonBox, QTextEdit, QMessageBox
)
from PyQt5.QtCore import Qt, QThread, pyqtSignal
from PyQt5.QtGui import QFont


class OllamaConnectionTestThread(QThread):
    """测试 Ollama 连接的线程"""
    connection_result = pyqtSignal(bool, str)
    
    def __init__(self, url, timeout=30):
        super().__init__()
        self.url = url
        self.timeout = timeout
    
    def run(self):
        try:
            # 只测试连接，不获取模型
            response = requests.get(f"{self.url}/api/tags", timeout=self.timeout)
            if response.status_code == 200:
                self.connection_result.emit(True, "连接成功")
            else:
                self.connection_result.emit(False, f"连接失败: HTTP {response.status_code}")
        except Exception as e:
            self.connection_result.emit(False, f"连接失败: {str(e)}")


class OllamaModelsFetchThread(QThread):
    """获取 Ollama 模型列表的线程"""
    models_received = pyqtSignal(list)
    error_occurred = pyqtSignal(str)
    
    def __init__(self, url, timeout=30):
        super().__init__()
        self.url = url
        self.timeout = timeout
    
    def run(self):
        try:
            response = requests.get(f"{self.url}/api/tags", timeout=self.timeout)
            if response.status_code == 200:
                models = response.json().get('models', [])
                model_names = [model.get('name', '') for model in models]
                self.models_received.emit(model_names)
            else:
                self.error_occurred.emit(f"获取模型失败: HTTP {response.status_code}")
        except Exception as e:
            self.error_occurred.emit(f"获取模型失败: {str(e)}")


class PromptDialog(QDialog):
    """提示词编辑对话框"""
    
    def __init__(self, title="", content="", parent=None):
        super().__init__(parent)
        self.setWindowTitle("编辑提示词")
        self.setMinimumSize(400, 300)
        self.title_input = QLineEdit(title)
        self.content_input = QTextEdit(content)
        self.init_ui()
    
    def init_ui(self):
        layout = QVBoxLayout()
        self.setLayout(layout)
        
        form_layout = QFormLayout()
        form_layout.addRow("标题:", self.title_input)
        form_layout.addRow("内容:", self.content_input)
        layout.addLayout(form_layout)
        
        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)
    
    def get_prompt_data(self):
        """获取提示词数据"""
        return {
            "title": self.title_input.text(),
            "content": self.content_input.toPlainText()
        }


class OllamaConfigWidget(QWidget):
    """Ollama 配置自定义组件"""
    
    def __init__(self, settings_manager, parent=None):
        super().__init__(parent)
        self.settings_manager = settings_manager
        self.connection_test_thread = None
        self.models_fetch_thread = None
        self.models = []
        self.prompts = []
        self.init_ui()
        self.load_settings()
    
    def init_ui(self):
        layout = QVBoxLayout()
        self.setLayout(layout)
        
        # 模块标题
        title = QLabel("Ollama 设置")
        title.setFont(QFont("Arial", 16, QFont.Bold))
        layout.addWidget(title)
        
        # 基础配置组
        basic_group = QGroupBox("基础配置")
        basic_layout = QFormLayout()
        
        # URL 输入
        self.url_input = QLineEdit()
        basic_layout.addRow("Ollama URL:", self.url_input)
        
        # 启用复选框
        self.enable_checkbox = QCheckBox()
        basic_layout.addRow("启用 Ollama 集成:", self.enable_checkbox)
        
        # 超时输入
        self.timeout_spinbox = QSpinBox()
        self.timeout_spinbox.setRange(1, 300)
        basic_layout.addRow("超时时间（秒）:", self.timeout_spinbox)
        
        basic_group.setLayout(basic_layout)
        layout.addWidget(basic_group)
        
        # 连接测试组
        test_group = QGroupBox("连接测试")
        test_layout = QVBoxLayout()
        
        # 测试连接按钮
        test_row = QHBoxLayout()
        self.test_button = QPushButton("测试连接")
        self.test_button.clicked.connect(self.test_connection)
        test_row.addWidget(self.test_button)
        
        self.connection_status = QLabel("未测试")
        self.connection_status.setStyleSheet("color: gray;")
        test_row.addWidget(self.connection_status)
        
        test_layout.addLayout(test_row)
        test_group.setLayout(test_layout)
        layout.addWidget(test_group)
        
        # 模型选择组
        model_group = QGroupBox("模型选择")
        model_layout = QVBoxLayout()
        
        # 模型选择
        model_row = QHBoxLayout()
        model_label = QLabel("选择模型:")
        model_row.addWidget(model_label)
        
        self.model_combo = QComboBox()
        self.model_combo.addItem("请刷新模型列表")
        model_row.addWidget(self.model_combo)
        
        self.refresh_button = QPushButton("刷新模型列表")
        self.refresh_button.clicked.connect(self.refresh_models)
        model_row.addWidget(self.refresh_button)
        
        model_layout.addLayout(model_row)
        model_group.setLayout(model_layout)
        layout.addWidget(model_group)
        
        # 提示词管理组
        prompt_group = QGroupBox("提示词管理")
        prompt_layout = QVBoxLayout()
        
        # 提示词选择
        select_row = QHBoxLayout()
        select_label = QLabel("选择提示词:")
        select_row.addWidget(select_label)
        
        self.prompt_combo = QComboBox()
        self.prompt_combo.currentIndexChanged.connect(self.on_prompt_selected)
        select_row.addWidget(self.prompt_combo)
        
        prompt_layout.addLayout(select_row)
        
        # 提示词列表和操作
        list_row = QHBoxLayout()
        
        # 提示词列表
        self.prompt_list = QListWidget()
        self.prompt_list.itemClicked.connect(self.on_prompt_item_clicked)
        list_row.addWidget(self.prompt_list, 3)
        
        # 提示词操作按钮
        button_layout = QVBoxLayout()
        
        self.add_prompt_button = QPushButton("新增")
        self.add_prompt_button.clicked.connect(self.add_prompt)
        button_layout.addWidget(self.add_prompt_button)
        
        self.edit_prompt_button = QPushButton("编辑")
        self.edit_prompt_button.clicked.connect(self.edit_prompt)
        self.edit_prompt_button.setEnabled(False)
        button_layout.addWidget(self.edit_prompt_button)
        
        self.delete_prompt_button = QPushButton("删除")
        self.delete_prompt_button.clicked.connect(self.delete_prompt)
        self.delete_prompt_button.setEnabled(False)
        button_layout.addWidget(self.delete_prompt_button)
        
        button_layout.addStretch()
        list_row.addLayout(button_layout, 1)
        
        prompt_layout.addLayout(list_row)
        
        # 提示词预览
        preview_label = QLabel("提示词内容:")
        prompt_layout.addWidget(preview_label)
        
        self.prompt_preview = QTextEdit()
        self.prompt_preview.setReadOnly(True)
        self.prompt_preview.setMaximumHeight(150)
        prompt_layout.addWidget(self.prompt_preview)
        
        prompt_group.setLayout(prompt_layout)
        layout.addWidget(prompt_group)
        
        # 高级配置组
        advanced_group = QGroupBox("高级配置")
        advanced_layout = QFormLayout()
        
        # 温度
        self.temperature_spinbox = QDoubleSpinBox()
        self.temperature_spinbox.setRange(0.0, 2.0)
        self.temperature_spinbox.setSingleStep(0.1)
        advanced_layout.addRow("温度:", self.temperature_spinbox)
        
        # 最大令牌数
        self.max_tokens_spinbox = QSpinBox()
        self.max_tokens_spinbox.setRange(1, 10000)
        advanced_layout.addRow("最大令牌数:", self.max_tokens_spinbox)
        
        # Top K
        self.top_k_spinbox = QSpinBox()
        self.top_k_spinbox.setRange(1, 100)
        advanced_layout.addRow("Top K:", self.top_k_spinbox)
        
        # Top P
        self.top_p_spinbox = QDoubleSpinBox()
        self.top_p_spinbox.setRange(0.0, 1.0)
        self.top_p_spinbox.setSingleStep(0.1)
        advanced_layout.addRow("Top P:", self.top_p_spinbox)
        
        # Num GPU
        self.num_gpu_spinbox = QSpinBox()
        self.num_gpu_spinbox.setRange(0, 10)
        advanced_layout.addRow("Num GPU:", self.num_gpu_spinbox)
        
        # Repeat Penalty
        self.repeat_penalty_spinbox = QDoubleSpinBox()
        self.repeat_penalty_spinbox.setRange(0.0, 2.0)
        self.repeat_penalty_spinbox.setSingleStep(0.1)
        advanced_layout.addRow("Repeat Penalty:", self.repeat_penalty_spinbox)
        
        # Repeat Last N
        self.repeat_last_n_spinbox = QSpinBox()
        self.repeat_last_n_spinbox.setRange(0, 200)
        advanced_layout.addRow("Repeat Last N:", self.repeat_last_n_spinbox)
        
        # TFS-Z
        self.tfs_z_spinbox = QDoubleSpinBox()
        self.tfs_z_spinbox.setRange(0.0, 2.0)
        self.tfs_z_spinbox.setSingleStep(0.1)
        advanced_layout.addRow("TFS-Z:", self.tfs_z_spinbox)
        
        # Num Keep
        self.num_keep_spinbox = QSpinBox()
        self.num_keep_spinbox.setRange(0, 1000)
        advanced_layout.addRow("Num Keep:", self.num_keep_spinbox)
        
        # Num Thread
        self.num_thread_spinbox = QSpinBox()
        self.num_thread_spinbox.setRange(1, 32)
        advanced_layout.addRow("Num Thread:", self.num_thread_spinbox)
        
        # Use mmap
        self.use_mmap_checkbox = QCheckBox()
        advanced_layout.addRow("使用 mmap:", self.use_mmap_checkbox)
        
        # Use mlock
        self.use_mlock_checkbox = QCheckBox()
        advanced_layout.addRow("使用 mlock:", self.use_mlock_checkbox)
        
        advanced_group.setLayout(advanced_layout)
        layout.addWidget(advanced_group)
        
        # 添加弹性空间
        layout.addStretch()
    
    def load_settings(self):
        """从 SettingsManager 加载设置"""
        try:
            self.url_input.setText(self.settings_manager.get('ollama.url'))
            self.enable_checkbox.setChecked(self.settings_manager.get('ollama.enable'))
            self.timeout_spinbox.setValue(int(self.settings_manager.get('ollama.timeout')))
            self.temperature_spinbox.setValue(float(self.settings_manager.get('ollama.temperature')))
            self.max_tokens_spinbox.setValue(int(self.settings_manager.get('ollama.max_tokens')))
            self.top_k_spinbox.setValue(int(self.settings_manager.get('ollama.top_k')))
            self.top_p_spinbox.setValue(float(self.settings_manager.get('ollama.top_p')))
            self.num_gpu_spinbox.setValue(int(self.settings_manager.get('ollama.num_gpu')))
            self.repeat_penalty_spinbox.setValue(float(self.settings_manager.get('ollama.repeat_penalty')))
            self.repeat_last_n_spinbox.setValue(int(self.settings_manager.get('ollama.repeat_last_n')))
            self.tfs_z_spinbox.setValue(float(self.settings_manager.get('ollama.tfs_z')))
            self.num_keep_spinbox.setValue(int(self.settings_manager.get('ollama.num_keep')))
            self.num_thread_spinbox.setValue(int(self.settings_manager.get('ollama.num_thread')))
            self.use_mmap_checkbox.setChecked(bool(self.settings_manager.get('ollama.use_mmap')))
            self.use_mlock_checkbox.setChecked(bool(self.settings_manager.get('ollama.use_mlock')))
            
            # 加载之前选择的模型
            try:
                saved_model = self.settings_manager.get('ollama.selected_model')
                if saved_model:
                    self.model_combo.clear()
                    self.model_combo.addItem(saved_model)
                    self.model_combo.setCurrentIndex(0)
            except:
                pass
            
            # 加载提示词
            self.load_prompts()
        except Exception as e:
            print(f"加载 Ollama 设置失败: {e}")
    
    def load_prompts(self):
        """加载提示词列表"""
        try:
            self.prompts = self.settings_manager.get('ollama.prompts')
            selected_prompt_id = self.settings_manager.get('ollama.selected_prompt')
            
            self.prompt_combo.clear()
            self.prompt_list.clear()
            
            for prompt in self.prompts:
                prompt_id = prompt.get('id', '')
                prompt_title = prompt.get('title', '')
                
                # 添加到下拉框
                self.prompt_combo.addItem(prompt_title, prompt_id)
                
                # 添加到列表
                item = QListWidgetItem(prompt_title)
                item.setData(Qt.UserRole, prompt_id)
                self.prompt_list.addItem(item)
                
                # 如果是选中的提示词，选中它
                if prompt_id == selected_prompt_id:
                    index = self.prompt_combo.findData(prompt_id)
                    if index >= 0:
                        self.prompt_combo.setCurrentIndex(index)
                    self.prompt_list.setCurrentRow(self.prompt_list.count() - 1)
                    self.update_prompt_preview(prompt)
            
            # 更新按钮状态
            self.update_button_states()
        except Exception as e:
            print(f"加载提示词失败: {e}")
    
    def save_settings(self):
        """保存设置到 SettingsManager"""
        try:
            self.settings_manager.set('ollama.url', self.url_input.text())
            self.settings_manager.set('ollama.enable', self.enable_checkbox.isChecked())
            self.settings_manager.set('ollama.timeout', self.timeout_spinbox.value())
            self.settings_manager.set('ollama.temperature', self.temperature_spinbox.value())
            self.settings_manager.set('ollama.max_tokens', self.max_tokens_spinbox.value())
            self.settings_manager.set('ollama.top_k', self.top_k_spinbox.value())
            self.settings_manager.set('ollama.top_p', self.top_p_spinbox.value())
            self.settings_manager.set('ollama.num_gpu', self.num_gpu_spinbox.value())
            self.settings_manager.set('ollama.repeat_penalty', self.repeat_penalty_spinbox.value())
            self.settings_manager.set('ollama.repeat_last_n', self.repeat_last_n_spinbox.value())
            self.settings_manager.set('ollama.tfs_z', self.tfs_z_spinbox.value())
            self.settings_manager.set('ollama.num_keep', self.num_keep_spinbox.value())
            self.settings_manager.set('ollama.num_thread', self.num_thread_spinbox.value())
            self.settings_manager.set('ollama.use_mmap', self.use_mmap_checkbox.isChecked())
            self.settings_manager.set('ollama.use_mlock', self.use_mlock_checkbox.isChecked())
            
            # 保存当前选择的模型
            if self.model_combo.currentText() and self.model_combo.currentText() != "请刷新模型列表" and self.model_combo.currentText() != "无可用模型":
                self.settings_manager.set('ollama.selected_model', self.model_combo.currentText())
            
            # 保存提示词
            self.save_prompts()
        except Exception as e:
            print(f"保存 Ollama 设置失败: {e}")
    
    def save_prompts(self):
        """保存提示词"""
        try:
            self.settings_manager.set('ollama.prompts', self.prompts)
        except Exception as e:
            print(f"保存提示词失败: {e}")
    
    def test_connection(self):
        """测试 Ollama 连接 - 只测试地址是否有效"""
        url = self.url_input.text().strip()
        if not url:
            self.connection_status.setText("请先输入 URL")
            self.connection_status.setStyleSheet("color: red;")
            return
        
        self.test_button.setEnabled(False)
        self.connection_status.setText("正在测试...")
        self.connection_status.setStyleSheet("color: blue;")
        
        # 创建并启动连接测试线程
        self.connection_test_thread = OllamaConnectionTestThread(url, self.timeout_spinbox.value())
        self.connection_test_thread.connection_result.connect(self.on_connection_result)
        self.connection_test_thread.start()
    
    def on_connection_result(self, success, message):
        """处理连接测试结果"""
        self.test_button.setEnabled(True)
        
        if success:
            self.connection_status.setText(message)
            self.connection_status.setStyleSheet("color: green;")
        else:
            self.connection_status.setText(message)
            self.connection_status.setStyleSheet("color: red;")
    
    def refresh_models(self):
        """刷新模型列表 - 只为了选择模型"""
        url = self.url_input.text().strip()
        if not url:
            self.model_combo.clear()
            self.model_combo.addItem("请先输入 URL")
            return
        
        self.refresh_button.setEnabled(False)
        self.model_combo.clear()
        self.model_combo.addItem("正在获取...")
        
        # 创建并启动模型获取线程
        self.models_fetch_thread = OllamaModelsFetchThread(url, self.timeout_spinbox.value())
        self.models_fetch_thread.models_received.connect(self.on_models_received)
        self.models_fetch_thread.error_occurred.connect(self.on_models_error)
        self.models_fetch_thread.start()
    
    def on_models_received(self, models):
        """处理模型列表接收"""
        self.refresh_button.setEnabled(True)
        self.models = models
        self.model_combo.clear()
        
        if models:
            self.model_combo.addItem("请选择模型")
            for model in models:
                self.model_combo.addItem(model)
            
            # 尝试加载之前保存的模型
            try:
                saved_model = self.settings_manager.get('ollama.selected_model')
                if saved_model:
                    index = self.model_combo.findText(saved_model)
                    if index >= 0:
                        self.model_combo.setCurrentIndex(index)
            except:
                pass
        else:
            self.model_combo.addItem("无可用模型")
    
    def on_models_error(self, error_msg):
        """处理模型获取错误"""
        self.refresh_button.setEnabled(True)
        self.model_combo.clear()
        self.model_combo.addItem(f"获取失败: {error_msg}")
    
    def on_prompt_selected(self, index):
        """当下拉框选择提示词时"""
        if index >= 0:
            prompt_id = self.prompt_combo.itemData(index)
            for prompt in self.prompts:
                if prompt.get('id') == prompt_id:
                    self.select_prompt(prompt)
                    break
    
    def on_prompt_item_clicked(self, item):
        """当列表项被点击时"""
        prompt_id = item.data(Qt.UserRole)
        for prompt in self.prompts:
            if prompt.get('id') == prompt_id:
                self.select_prompt(prompt)
                break
    
    def select_prompt(self, prompt):
        """选择一个提示词"""
        prompt_id = prompt.get('id', '')
        
        # 更新下拉框选择
        index = self.prompt_combo.findData(prompt_id)
        if index >= 0:
            self.prompt_combo.setCurrentIndex(index)
        
        # 更新列表选择
        for i in range(self.prompt_list.count()):
            item = self.prompt_list.item(i)
            if item.data(Qt.UserRole) == prompt_id:
                self.prompt_list.setCurrentItem(item)
                break
        
        # 更新预览
        self.update_prompt_preview(prompt)
        
        # 更新按钮状态
        self.update_button_states()
        
        # 保存当前选择的提示词
        try:
            self.settings_manager.set('ollama.selected_prompt', prompt_id)
        except Exception as e:
            print(f"保存选择的提示词失败: {e}")
    
    def update_prompt_preview(self, prompt):
        """更新提示词预览"""
        content = prompt.get('content', '')
        self.prompt_preview.setText(content)
    
    def update_button_states(self):
        """更新按钮状态"""
        has_selection = self.prompt_list.currentRow() >= 0
        self.edit_prompt_button.setEnabled(has_selection)
        self.delete_prompt_button.setEnabled(has_selection)
    
    def add_prompt(self):
        """新增提示词"""
        dialog = PromptDialog("", "", self)
        if dialog.exec_() == QDialog.Accepted:
            prompt_data = dialog.get_prompt_data()
            
            # 生成新的ID
            import uuid
            new_id = str(uuid.uuid4())
            
            new_prompt = {
                "id": new_id,
                "title": prompt_data["title"],
                "content": prompt_data["content"]
            }
            
            self.prompts.append(new_prompt)
            self.load_prompts()
            
            # 选择新添加的提示词
            self.select_prompt(new_prompt)
    
    def edit_prompt(self):
        """编辑提示词"""
        current_row = self.prompt_list.currentRow()
        if current_row < 0:
            return
        
        item = self.prompt_list.item(current_row)
        prompt_id = item.data(Qt.UserRole)
        
        # 找到对应的提示词
        prompt_index = -1
        for i, prompt in enumerate(self.prompts):
            if prompt.get('id') == prompt_id:
                prompt_index = i
                break
        
        if prompt_index >= 0:
            prompt = self.prompts[prompt_index]
            dialog = PromptDialog(prompt.get('title', ''), prompt.get('content', ''), self)
            if dialog.exec_() == QDialog.Accepted:
                prompt_data = dialog.get_prompt_data()
                self.prompts[prompt_index]["title"] = prompt_data["title"]
                self.prompts[prompt_index]["content"] = prompt_data["content"]
                self.load_prompts()
                self.select_prompt(self.prompts[prompt_index])
    
    def delete_prompt(self):
        """删除提示词"""
        current_row = self.prompt_list.currentRow()
        if current_row < 0:
            return
        
        item = self.prompt_list.item(current_row)
        prompt_id = item.data(Qt.UserRole)
        
        # 确认删除
        reply = QMessageBox.question(
            self, 
            "确认删除", 
            "确定要删除这个提示词吗？",
            QMessageBox.Yes | QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            # 找到对应的提示词并删除
            for i, prompt in enumerate(self.prompts):
                if prompt.get('id') == prompt_id:
                    self.prompts.pop(i)
                    break
            
            self.load_prompts()
