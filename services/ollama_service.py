import requests
import json
import re
from PyQt5.QtCore import QObject, pyqtSignal, QThread
from core.event_bus import event_bus


class OllamaService(QObject):
    """
    Ollama 调用模块
    
    功能：
    - 从Ollama设置页面读取并验证必要的连接参数
    - 提供标准化接口接收输入字符串
    - 根据预设提示词模板构建完整请求
    - 通过Ollama API将请求数据发送至指定模型
    - 接收并解析模型返回结果
    - 采用信号槽机制实现模块间通信
    """
    
    # 信号定义
    response_received = pyqtSignal(str, dict)  # 发送解析结果和元数据
    error_occurred = pyqtSignal(str, str)      # 发送错误信息
    processing_started = pyqtSignal()          # 开始处理
    processing_finished = pyqtSignal()         # 处理完成
    
    def __init__(self):
        super().__init__()
        self._config_cache = {}
        self._validate_config()
        
        # 订阅配置更新事件
        event_bus.subscribe('config_updated', self._on_config_updated)
    
    def _validate_config(self):
        """
        验证Ollama配置参数
        """
        try:
            # 读取配置
            self.url = self._get_config('ollama.url', 'http://localhost:11434')
            self.timeout = self._get_config('ollama.timeout', 30)
            self.enabled = self._get_config('ollama.enable', False)
            
            # 验证URL格式
            if not re.match(r'^https?://', self.url):
                raise ValueError("Ollama URL 格式无效")
            
            # 验证超时设置
            if not isinstance(self.timeout, (int, float)) or self.timeout <= 0:
                raise ValueError("超时时间必须大于0")
            
        except Exception as e:
            self.error_occurred.emit("配置验证失败", str(e))
            self.enabled = False
    
    def _get_config(self, key, default=None):
        """
        获取配置信息
        
        参数:
            key (str): 配置键
            default (Any): 默认值
        
        返回:
            Any: 配置值
        """
        if key in self._config_cache:
            return self._config_cache[key]
        
        # 发布配置请求事件
        config_data = {'key': key, 'value': None}
        event_bus.publish('config_request', config_data)
        
        # 返回配置值或默认值
        return config_data.get('value', default)
    
    def _on_config_updated(self, config_data):
        """
        处理配置更新事件
        
        参数:
            config_data (dict): 配置数据
        """
        if isinstance(config_data, dict):
            for key, value in config_data.items():
                self._config_cache[key] = value
    
    def get_available_models(self):
        """
        获取可用的模型列表
        """
        if not self.enabled:
            return []
        
        try:
            response = requests.get(f"{self.url}/api/tags", timeout=self.timeout)
            response.raise_for_status()
            data = response.json()
            return [model['name'] for model in data.get('models', [])]
        except Exception as e:
            self.error_occurred.emit("获取模型列表失败", str(e))
            return []
    
    def generate(self, prompt, model=None, **kwargs):
        """
        生成文本
        
        参数:
            prompt: 输入文本
            model: 模型名称（可选，默认使用配置中的模型）
            **kwargs: 其他参数
        """
        if not self.enabled:
            self.error_occurred.emit("服务未启用", "Ollama 服务已被禁用")
            return
        
        # 使用配置中的模型（如果未指定）
        if model is None:
            model = self._get_config('ollama.selected_model', '')
            if not model:
                self.error_occurred.emit("模型未选择", "请在设置中选择一个 Ollama 模型")
                return
        
        # 从配置中获取提示词模板
        prompt_template = self._get_config('ollama.prompt_template', '')
        
        # 构建请求数据
        request_data = {
            "model": model,
            "prompt": prompt,
            "stream": False,
            "options": {
                "temperature": self._get_config('ollama.temperature', 0.7),
                "max_tokens": self._get_config('ollama.max_tokens', 1000),
                "top_k": self._get_config('ollama.top_k', 40),
                "top_p": self._get_config('ollama.top_p', 0.9),
                # "num_gpu": self._get_config('ollama.num_gpu', 0),
                "repeat_penalty": self._get_config('ollama.repeat_penalty', 1.1),
                "repeat_last_n": self._get_config('ollama.repeat_last_n', 64),
                "tfs_z": self._get_config('ollama.tfs_z', 1.0),
                "num_keep": self._get_config('ollama.num_keep', 0),
                "num_thread": self._get_config('ollama.num_thread', 0),
                "use_mmap": self._get_config('ollama.use_mmap', True),
                "use_mlock": self._get_config('ollama.use_mlock', False)
            }
        }

        print(f"OllamaService: 请求数据 - {request_data}")
        
        # 启动处理线程
        thread = OllamaRequestThread(self.url, request_data, self.timeout, self)
        thread.response_received.connect(self._on_response_received)
        thread.error_occurred.connect(self._on_error_occurred)
        thread.start()
        
        self.processing_started.emit()
    
    def _on_response_received(self, response, metadata):
        """
        处理响应
        """
        try:
            # 解析响应
            if 'response' in response:
                result = response['response']
                self.response_received.emit(result, metadata)
            else:
                self.error_occurred.emit("响应格式错误", "无效的响应格式")
        except Exception as e:
            self.error_occurred.emit("解析响应失败", str(e))
        finally:
            self.processing_finished.emit()
    
    def _on_error_occurred(self, error_message, error_detail):
        """
        处理错误
        """
        self.error_occurred.emit(error_message, error_detail)
        self.processing_finished.emit()


class OllamaRequestThread(QThread):
    """
    Ollama 请求线程
    """
    
    response_received = pyqtSignal(dict, dict)
    error_occurred = pyqtSignal(str, str)
    
    def __init__(self, url, request_data, timeout, parent=None):
        super().__init__(parent)
        self.url = url
        self.request_data = request_data
        self.timeout = timeout
    
    def run(self):
        """
        执行请求
        """
        try:
            response = requests.post(
                f"{self.url}/api/generate",
                json=self.request_data,
                timeout=self.timeout
            )
            response.raise_for_status()
            data = response.json()
            
            # 构建元数据
            metadata = {
                "model": self.request_data.get('model'),
                "prompt_length": len(self.request_data.get('prompt', '')),
                "response_length": len(data.get('response', ''))
            }
            
            self.response_received.emit(data, metadata)
        except requests.exceptions.RequestException as e:
            self.error_occurred.emit("网络请求失败", str(e))
        except json.JSONDecodeError as e:
            self.error_occurred.emit("解析响应失败", str(e))
        except Exception as e:
            self.error_occurred.emit("未知错误", str(e))
