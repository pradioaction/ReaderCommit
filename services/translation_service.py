from PyQt5.QtCore import QObject, pyqtSignal
from core.event_bus import event_bus
from .ollama_service import OllamaService


class TranslationService(QObject):
    """
    翻译模块
    
    功能：
    - 从翻译服务设置界面获取并验证服务配置参数
    - 实现槽函数以接收翻译请求
    - 根据配置自动路由请求至相应的翻译处理子模块
    - 建立与目标翻译服务的通信机制
    - 通过预设信号将结果转发至BookManager模块
    """
    
    # 信号定义
    translation_completed = pyqtSignal(str, str, str, str, str)  # 翻译完成信号
    # 参数：翻译结果, 书本UUID, 段落UUID, 句子UUID, 服务类型
    
    translation_failed = pyqtSignal(str, str, str, str, str)     # 翻译失败信号
    # 参数：错误信息, 书本UUID, 段落UUID, 句子UUID, 服务类型
    
    processing_started = pyqtSignal()                            # 开始处理
    processing_finished = pyqtSignal()                           # 处理完成
    
    def __init__(self):
        super().__init__()
        self._services = {}  # 存储不同的翻译服务实例
        self._config_cache = {}
        self._init_services()
        
        # 订阅事件
        event_bus.subscribe('config_updated', self._on_config_updated)
        event_bus.subscribe('translation_request', self._on_translation_request)
    
    def _init_services(self):
        """
        初始化翻译服务实例
        """
        # 初始化Ollama服务
        self._services['ollama'] = OllamaService()
        self._services['ollama'].response_received.connect(self._on_translation_response)
        self._services['ollama'].error_occurred.connect(self._on_translation_error)
        self._services['ollama'].processing_started.connect(self.processing_started)
        self._services['ollama'].processing_finished.connect(self.processing_finished)
        
        # 这里可以添加其他翻译服务
        # self._services['baidu'] = BaiduTranslationService()
        # self._services['google'] = GoogleTranslationService()
    
    def translate(self, text, book_uuid, paragraph_uuid, sentence_uuid):
        """
        翻译文本
        
        参数:
            text: 待翻译的文本
            book_uuid: 书本UUID
            paragraph_uuid: 段落UUID
            sentence_uuid: 句子UUID
        """
        print(f"TranslationService: 收到翻译请求 - 文本: {text[:50]}... 书籍UUID: {book_uuid} 段落UUID: {paragraph_uuid} 句子UUID: {sentence_uuid}")
        
        # 验证配置
        if not self._validate_config():
            print("TranslationService: 配置验证失败")
            return
        
        # 获取当前选择的翻译服务
        service_type = self._get_config('translation.selected_service', '')
        print(f"TranslationService: 选择的翻译服务: {service_type}")
        
        if service_type not in self._services:
            self.translation_failed.emit(
                f"不支持的翻译服务: {service_type}",
                book_uuid,
                paragraph_uuid,
                sentence_uuid,
                service_type
            )
            return
        
        # 构建翻译提示词
        prompt = self._build_translation_prompt(text)
        
        # 保存上下文信息
        self._current_context = {
            'book_uuid': book_uuid,
            'paragraph_uuid': paragraph_uuid,
            'sentence_uuid': sentence_uuid,
            'service_type': service_type
        }
        
        # 调用相应的翻译服务
        service = self._services[service_type]
        service.generate(prompt)
    
    def _validate_config(self):
        """
        验证翻译服务配置
        """
        try:
            # 检查翻译服务是否启用
            enabled = self._get_config('translation.enabled', False)
            if not enabled:
                return False
            
            # 检查是否选择了翻译服务
            service_type = self._get_config('translation.selected_service', '')
            if not service_type:
                return False
            
            return True
        except Exception as e:
            return False
    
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
    
    def _build_translation_prompt(self, text):
        """
        构建翻译提示词
        
        参数:
            text: 待翻译的文本
        
        返回:
            str: 构建好的提示词
        """
        # 获取当前选择的提示词
        selected_prompt_id = self._get_config('ollama.selected_prompt', '')
        prompts = self._get_config('ollama.prompts', [])
        
        # 查找选中的提示词
        prompt_template = ""
        for prompt in prompts:
            if prompt['id'] == selected_prompt_id:
                prompt_template = prompt['content']
                break
        
        # 替换模板中的占位符
        checked_prompt = f"{text}\n\n{prompt_template}"

        return checked_prompt
    
    def _on_translation_response(self, result, metadata):
        """
        处理翻译响应
        """
        if hasattr(self, '_current_context'):
            context = self._current_context
            print(f"TranslationService: 收到翻译结果 - 服务: {context['service_type']} 结果: {result[:50]}...")
            
            # 通过事件总线发布翻译完成事件
            result_data = {
                'result': result,
                'book_uuid': context['book_uuid'],
                'paragraph_uuid': context['paragraph_uuid'],
                'sentence_uuid': context['sentence_uuid'],
                'service_type': context['service_type']
            }
            event_bus.publish('translation_completed', result_data)
            delattr(self, '_current_context')
    
    def _on_translation_error(self, error_message, error_detail):
        """
        处理翻译错误
        """
        if hasattr(self, '_current_context'):
            context = self._current_context
            # 通过事件总线发布翻译失败事件
            error_data = {
                'error_message': f"{error_message}: {error_detail}",
                'book_uuid': context['book_uuid'],
                'paragraph_uuid': context['paragraph_uuid'],
                'sentence_uuid': context['sentence_uuid'],
                'service_type': context['service_type']
            }
            event_bus.publish('translation_failed', error_data)
            delattr(self, '_current_context')
    
    def _on_translation_request(self, translation_data):
        """
        处理翻译请求事件
        
        参数:
            translation_data (dict): 翻译请求数据
        """
        if not isinstance(translation_data, dict):
            return
        
        text = translation_data.get('text', '')
        book_uuid = translation_data.get('book_uuid', '')
        paragraph_uuid = translation_data.get('paragraph_uuid', '')
        sentence_uuid = translation_data.get('sentence_uuid', '')
        
        print(f"TranslationService: 收到翻译请求 - 文本: {text[:50]}... 书籍UUID: {book_uuid} 段落UUID: {paragraph_uuid} 句子UUID: {sentence_uuid}")
        
        # 调用translate方法处理翻译请求
        self.translate(text, book_uuid, paragraph_uuid, sentence_uuid)
    
    def get_available_services(self):
        """
        获取可用的翻译服务列表
        
        返回:
            dict: 服务类型 -> 服务名称
        """
        return {
            'ollama': 'Ollama 本地模型',
            # 这里可以添加其他翻译服务
            # 'baidu': '百度翻译',
            # 'google': '谷歌翻译'
        }
    
    def is_service_available(self, service_type):
        """
        检查服务是否可用
        
        参数:
            service_type: 服务类型
        
        返回:
            bool: 是否可用
        """
        if service_type not in self._services:
            return False
        
        # 对于Ollama，检查其是否启用
        if service_type == 'ollama':
            return self._get_config('ollama.enable', False)
        
        return True
