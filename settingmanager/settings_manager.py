# 设置管理器类

import json
import os
import sys
from PyQt5.QtCore import QObject, pyqtSignal
from .config_module import ConfigModule
from core.event_bus import event_bus


def debug_log(message):
    """
    打印调试日志

    将调试信息输出到标准输出，并立即刷新缓冲区以确保日志及时显示。

    参数:
        message (str): 要打印的调试信息

    返回:
        无

    副作用:
        向标准输出打印日志，并刷新输出缓冲区

    异常:
        无
    """
    print(f"[DEBUG] {message}")
    sys.stdout.flush()


class ValidationError(Exception):
    """
    配置验证错误异常类

    用于表示配置项验证过程中发生的错误。
    """
    pass


class SettingsManager(QObject):
    """
    设置管理器类

    该类负责管理应用程序的所有配置参数，采用模块化设置管理架构。

    核心特性:
        - 模块化设置管理架构
        - 先模块后设置的层级管理模式
        - 标准的设置项数据结构
        - 首次初始化机制
        - 完整的错误处理和日志记录
        - 模块注册接口规范
    """

    APP_NAME = "QSDReader"
    CONFIG_FILENAME = "settings.json"
    MODULE_CONFIG_FILENAME = "module_config.json"

    FONT_SIZE_MIN = 8
    FONT_SIZE_MAX = 72

    # 信号定义
    config_loaded = pyqtSignal()
    module_registered = pyqtSignal(str)

    def __init__(self):
        """
        初始化SettingsManager实例

        参数:
            无

        副作用:
            初始化配置数据，设置默认值，加载保存的配置

        异常:
            无
        """
        super().__init__()
        self._config = {}
        self._modules = {}
        self._module_config = {}
        self._load_module_config()
        self._load_default_config()
        self._load_config()
        
        # 订阅配置请求事件
        event_bus.subscribe('config_request', self._on_config_request)

    def _get_config_dir(self):
        """
        获取配置文件存储目录

        根据操作系统返回合适的配置存储目录。

        参数:
            无

        返回:
            str: 配置文件目录路径

        副作用:
            如目录不存在则创建

        异常:
            无
        """
        if sys.platform == "win32":
            app_data = os.environ.get("APPDATA", os.path.expanduser("~"))
        elif sys.platform == "darwin":
            app_data = os.path.join(os.path.expanduser("~"), "Library", "Application Support")
        else:
            app_data = os.environ.get("XDG_CONFIG_HOME", os.path.join(os.path.expanduser("~"), ".config"))

        config_dir = os.path.join(app_data, self.APP_NAME)

        if not os.path.exists(config_dir):
            os.makedirs(config_dir, exist_ok=True)

        return config_dir

    def _get_config_path(self):
        """
        获取配置文件完整路径

        参数:
            无

        返回:
            str: 配置文件完整路径

        副作用:
            无

        异常:
            无
        """
        return os.path.join(self._get_config_dir(), self.CONFIG_FILENAME)

    def _get_module_config_path(self):
        """
        获取模块配置文件路径

        参数:
            无

        返回:
            str: 模块配置文件路径

        副作用:
            无

        异常:
            无
        """
        # 模块配置文件位于settingmanager目录中
        return os.path.join(os.path.dirname(os.path.abspath(__file__)), self.MODULE_CONFIG_FILENAME)

    def _load_module_config(self):
        """
        加载模块配置

        由于模块配置文件已被移除，直接使用默认配置。

        参数:
            无

        返回:
            无

        副作用:
            初始化模块配置

        异常:
            无
        """
        debug_log("使用默认模块配置")
        self._module_config = {
            "modules": [
                {
                    "name": "general",
                    "description": "通用设置",
                    "settings": [
                        {
                            "key": "system_font_size",
                            "type": "number",
                            "value": 14,
                            "describe": "系统字体大小"
                        },
                        {
                            "key": "reading_font_size",
                            "type": "number",
                            "value": 16,
                            "describe": "阅读文本字体大小"
                        },
                        {
                            "key": "max_files",
                            "type": "number",
                            "value": 10,
                            "describe": "最大同时打开文件数"
                        },
                        {
                            "key": "allowed_extensions",
                            "type": "array",
                            "value": [".json", ".txt", ".md", ".readhis"],
                            "describe": "允许的文件扩展名"
                        },
                        {
                            "key": "max_file_size",
                            "type": "number",
                            "value": 10 * 1024 * 1024,
                            "describe": "最大文件大小（MB）"
                        },
                        {
                            "key": "recent_files",
                            "type": "array",
                            "value": [],
                            "describe": "最近打开的文件列表"
                        },
                        {
                            "key": "last_folder",
                            "type": "string",
                            "value": "",
                            "describe": "上次打开的文件夹路径"
                        },
                        {
                            "key": "last_opened_file",
                            "type": "string",
                            "value": "",
                            "describe": "上次打开的文件路径"
                        }
                    ]
                },
                {
                    "name": "ollama",
                    "description": "Ollama 设置",
                    "settings": [
                        {
                            "key": "url",
                            "type": "string",
                            "value": "http://127.0.0.1:11434",
                            "describe": "Ollama URL"
                        },
                        {
                            "key": "enable",
                            "type": "boolean",
                            "value": True,
                            "describe": "启用 Ollama 集成"
                        },
                        {
                            "key": "timeout",
                            "type": "number",
                            "value": 30,
                            "describe": "超时时间（秒）"
                        },
                        {
                            "key": "temperature",
                            "type": "number",
                            "value": 0.7,
                            "describe": "温度"
                        },
                        {
                            "key": "max_tokens",
                            "type": "number",
                            "value": 2048,
                            "describe": "最大令牌数"
                        },
                        {
                            "key": "top_k",
                            "type": "number",
                            "value": 40,
                            "describe": "Top K"
                        },
                        {
                            "key": "top_p",
                            "type": "number",
                            "value": 0.9,
                            "describe": "Top P"
                        },
                        {
                            "key": "num_gpu",
                            "type": "number",
                            "value": 1,
                            "describe": "Num GPU"
                        },
                        {
                            "key": "repeat_penalty",
                            "type": "number",
                            "value": 1.1,
                            "describe": "Repeat Penalty"
                        },
                        {
                            "key": "repeat_last_n",
                            "type": "number",
                            "value": 64,
                            "describe": "Repeat Last N"
                        },
                        {
                            "key": "tfs_z",
                            "type": "number",
                            "value": 1.0,
                            "describe": "TFS-Z"
                        },
                        {
                            "key": "num_keep",
                            "type": "number",
                            "value": 0,
                            "describe": "Num Keep"
                        },
                        {
                            "key": "num_thread",
                            "type": "number",
                            "value": 4,
                            "describe": "Num Thread"
                        },
                        {
                            "key": "use_mmap",
                            "type": "boolean",
                            "value": True,
                            "describe": "使用 mmap"
                        },
                        {
                            "key": "use_mlock",
                            "type": "boolean",
                            "value": False,
                            "describe": "使用 mlock"
                        },
                        {
                            "key": "selected_model",
                            "type": "string",
                            "value": "",
                            "describe": "选择的模型"
                        },
                        {
                            "key": "prompts",
                            "type": "array",
                            "value": [
                                {
                                    "id": "1",
                                    "title": "默认提示词",
                                    "content": "请帮我处理以下内容："
                                }
                            ],
                            "describe": "提示词列表"
                        },
                        {
                            "key": "selected_prompt",
                            "type": "string",
                            "value": "1",
                            "describe": "选择的提示词ID"
                        }
                    ]
                },
                {
                    "name": "translation",
                    "description": "翻译服务设置",
                    "settings": [
                        {
                            "key": "selected_service",
                            "type": "string",
                            "value": "ollama",
                            "describe": "选择的翻译服务"
                        },
                        {
                            "key": "enabled",
                            "type": "boolean",
                            "value": True,
                            "describe": "启用翻译服务"
                        }
                    ]
                }
            ]
        }

    def _create_default_config(self):
        """
        创建默认配置

        参数:
            无

        返回:
            无

        副作用:
            初始化默认配置

        异常:
            无
        """
        self._config = {
            "font": {
                "size": 14
            },
            "file": {
                "max_files": 10,
                "allowed_extensions": [".json", ".txt", ".md", ".readhis"],
                "max_file_size": 10 * 1024 * 1024
            }
        }

    def _load_default_config(self):
        """
        加载默认配置值

        基于模块配置设置所有配置项的默认值，使用标准化的设置项数据结构。

        参数:
            无

        返回:
            无

        副作用:
            重置self._config为默认值

        异常:
            无
        """
        self._config = {}

        # 从模块配置加载默认值，使用标准化的设置项数据结构
        if "modules" in self._module_config:
            for module_info in self._module_config["modules"]:
                module_name = module_info.get("name")
                if module_name:
                    self._config[module_name] = {}
                    if "settings" in module_info:
                        for setting in module_info["settings"]:
                            key = setting.get("key")
                            if key is not None:
                                # 使用标准化的设置项数据结构
                                self._config[module_name][key] = {
                                    "key": key,
                                    "type": setting.get("type", "string"),
                                    "value": setting.get("value")
                                }

    def _load_config(self):
        """
        从文件加载配置

        如果配置文件存在则加载，否则使用默认配置并触发首次初始化机制。

        参数:
            无

        返回:
            无

        副作用:
            更新self._config，触发config_loaded信号

        异常:
            无
        """
        config_path = self._get_config_path()

        # 先加载默认配置
        self._load_default_config()

        if not os.path.exists(config_path):
            debug_log("配置文件不存在，使用默认配置并触发首次初始化")
            # 触发首次初始化机制
            self._initialize_modules()
            # 保存初始配置
            self.save_config()
        else:
            try:
                with open(config_path, "r", encoding="utf-8") as f:
                    loaded_config = json.load(f)

                self._merge_config(loaded_config)
                debug_log(f"配置加载成功: {config_path}")
            except Exception as e:
                debug_log(f"加载配置文件失败: {e}，使用默认配置")

        # 触发配置加载完成信号
        self.config_loaded.emit()

    def _initialize_modules(self):
        """
        初始化模块

        向所有已注册模块请求初始设置值。

        参数:
            无

        返回:
            无

        副作用:
            更新模块的初始设置值

        异常:
            无
        """
        debug_log("初始化模块...")
        for module_name, module in self._modules.items():
            try:
                # 调用模块的初始化方法获取初始设置值
                if hasattr(module, "get_initial_settings"):
                    initial_settings = module.get_initial_settings()
                    if initial_settings:
                        # 处理通用模块的特殊情况
                        if module_name == "general":
                            # 通用模块包含 font 和 file 配置
                            for config_type, config_values in initial_settings.items():
                                if config_type in self._config:
                                    for key, value in config_values.items():
                                        if key in self._config[config_type]:
                                            self._config[config_type][key] = value
                        else:
                            # 处理其他模块
                            for key, value in initial_settings.items():
                                if module_name in self._config and key in self._config[module_name]:
                                    self._config[module_name][key] = value
                        debug_log(f"模块 {module_name} 初始化成功")
            except Exception as e:
                debug_log(f"初始化模块 {module_name} 失败: {e}")

    def register_module(self, module):
        """
        注册模块

        注册一个模块，要求模块实现获取模块名称、fromJson和toJson方法。

        参数:
            module: 要注册的模块对象

        返回:
            bool: 注册成功返回True，失败返回False

        副作用:
            将模块添加到注册列表中，触发module_registered信号

        异常:
            无
        """
        try:
            # 检查模块是否实现了必要的方法
            if not hasattr(module, "get_module_name"):
                debug_log("模块缺少get_module_name方法")
                return False
            if not hasattr(module, "fromJson"):
                debug_log("模块缺少fromJson方法")
                return False
            if not hasattr(module, "toJson"):
                debug_log("模块缺少toJson方法")
                return False

            module_name = module.get_module_name()
            if not module_name:
                debug_log("模块名称为空")
                return False

            # 注册模块
            self._modules[module_name] = module
            debug_log(f"模块 {module_name} 注册成功")

            # 触发模块注册信号
            self.module_registered.emit(module_name)

            return True
        except Exception as e:
            debug_log(f"注册模块失败: {e}")
            return False

    def unregister_module(self, module_name):
        """
        注销模块

        从注册列表中移除指定的模块。

        参数:
            module_name (str): 模块名称

        返回:
            bool: 注销成功返回True，失败返回False

        副作用:
            从注册列表中移除模块

        异常:
            无
        """
        try:
            if module_name in self._modules:
                del self._modules[module_name]
                debug_log(f"模块 {module_name} 注销成功")
                return True
            return False
        except Exception as e:
            debug_log(f"注销模块失败: {e}")
            return False

    def get_registered_modules(self):
        """
        获取所有已注册的模块

        参数:
            无

        返回:
            dict: 已注册的模块字典

        副作用:
            无

        异常:
            无
        """
        return self._modules.copy()

    def _merge_config(self, loaded_config):
        """
        合并加载的配置到当前配置

        递归合并配置字典，只更新存在的键。

        参数:
            loaded_config (dict): 从文件加载的配置

        返回:
            无

        副作用:
            更新self._config

        异常:
            无
        """
        def _merge_dict(target, source):
            for key, value in source.items():
                if key in target and isinstance(target[key], dict) and isinstance(value, dict):
                    _merge_dict(target[key], value)
                elif key in target:
                    target[key] = value

        _merge_dict(self._config, loaded_config)

    def save_config(self):
        """
        保存当前配置到文件

        参数:
            无

        返回:
            bool: 保存成功返回True，失败返回False

        副作用:
            写入配置文件

        异常:
            无
        """
        try:
            config_path = self._get_config_path()

            with open(config_path, "w", encoding="utf-8") as f:
                json.dump(self._config, f, ensure_ascii=False, indent=2)

            debug_log(f"配置保存成功: {config_path}")
            return True
        except Exception as e:
            debug_log(f"保存配置失败: {e}")
            return False

    def _validate_font_size(self, value):
        """
        验证字体大小

        参数:
            value: 要验证的字体大小

        返回:
            int: 验证后的字体大小

        副作用:
            无

        异常:
            ValidationError: 当值无效时
        """
        try:
            size = int(value)
            if size < self.FONT_SIZE_MIN or size > self.FONT_SIZE_MAX:
                raise ValidationError(f"字体大小必须在{self.FONT_SIZE_MIN}-{self.FONT_SIZE_MAX}之间")
            return size
        except (TypeError, ValueError):
            raise ValidationError("字体大小必须是整数")



    def _validate_positive_number(self, value, min_val=0):
        """
        验证正数

        参数:
            value: 要验证的值
            min_val: 最小值，默认为0

        返回:
            int/float: 验证后的值

        副作用:
            无

        异常:
            ValidationError: 当值无效时
        """
        try:
            num = float(value)
            if num < min_val:
                raise ValidationError(f"值必须大于等于{min_val}")
            return num
        except (TypeError, ValueError):
            raise ValidationError("值必须是数字")

    def _validate_list(self, value, item_type=str):
        """
        验证列表

        参数:
            value: 要验证的值
            item_type: 列表项类型，默认为str

        返回:
            list: 验证后的列表

        副作用:
            无

        异常:
            ValidationError: 当值无效时
        """
        if not isinstance(value, list):
            raise ValidationError("值必须是列表")

        for item in value:
            if not isinstance(item, item_type):
                raise ValidationError(f"列表项必须是{item_type.__name__}类型")

        return value

    def _get_nested_config(self, key_path):
        """
        获取嵌套配置值

        参数:
            key_path (str): 配置键路径，用点号分隔，如'font.size'

        返回:
            any: 配置值

        副作用:
            无

        异常:
            KeyError: 当键路径不存在时
        """
        keys = key_path.split('.')
        value = self._config

        for key in keys:
            if not isinstance(value, dict) or key not in value:
                raise KeyError(f"配置项不存在: {key_path}")
            value = value[key]

        # 如果是标准化的设置项数据结构，返回value字段
        if isinstance(value, dict) and "value" in value:
            return value["value"]

        return value

    def _set_nested_config(self, key_path, value):
        """
        设置嵌套配置值

        参数:
            key_path (str): 配置键路径，用点号分隔
            value: 要设置的值

        返回:
            无

        副作用:
            更新self._config

        异常:
            KeyError: 当键路径不存在时
        """
        keys = key_path.split('.')
        config = self._config

        for key in keys[:-1]:
            if not isinstance(config, dict) or key not in config:
                raise KeyError(f"配置项不存在: {key_path}")
            config = config[key]

        if keys[-1] not in config:
            raise KeyError(f"配置项不存在: {key_path}")

        # 如果是标准化的设置项数据结构，只更新value字段
        if isinstance(config[keys[-1]], dict) and "value" in config[keys[-1]]:
            config[keys[-1]]["value"] = value
        else:
            config[keys[-1]] = value

    def get(self, key_path=None):
        """
        获取配置项

        如果指定了键路径，则返回对应配置项的值；否则返回所有配置的字典副本。

        参数:
            key_path (str, optional): 配置键路径，如'font.size'

        返回:
            any or dict: 指定配置项的值，或包含所有配置的字典

        副作用:
            无

        异常:
            KeyError: 当键路径不存在时
        """
        try:
            if key_path is None:
                return self._deep_copy_config()

            return self._get_nested_config(key_path)
        except Exception as e:
            debug_log(f"获取配置项失败: {e}")
            raise

    def set(self, key_path, value, validate=True):
        """
        设置配置项的值

        更新指定配置项的值，并进行有效性验证。

        参数:
            key_path (str): 配置键路径
            value: 新的配置值
            validate (bool): 是否进行验证，默认为True

        返回:
            bool: 设置成功返回True

        副作用:
            更新配置值

        异常:
            KeyError: 当键路径不存在时
            ValidationError: 当值无效时
        """
        try:
            if validate:
                value = self._validate_config_item(key_path, value)

            self._set_nested_config(key_path, value)
            
            # 发布配置更新事件
            config_update_data = {key_path: value}
            event_bus.publish('config_updated', config_update_data)
            print(f"SettingsManager: 发布配置更新 - 键: {key_path} 值: {value}")
            
            return True
        except Exception as e:
            debug_log(f"设置配置项失败: {e}")
            raise

    def _get_setting_type(self, key_path):
        """
        获取设置项的类型

        根据键路径从模块配置中获取设置项的类型。

        参数:
            key_path (str): 配置键路径

        返回:
            str: 设置项的类型

        副作用:
            无

        异常:
            无
        """
        parts = key_path.split('.')
        if len(parts) < 2:
            return None

        module_name = parts[0]
        setting_key = parts[1]

        if "modules" in self._module_config:
            for module_info in self._module_config["modules"]:
                if module_info.get("name") == module_name:
                    if "settings" in module_info:
                        for setting in module_info["settings"]:
                            if setting.get("key") == setting_key:
                                return setting.get("type")

        return None

    def _validate_config_item(self, key_path, value):
        """
        验证配置项

        根据键路径验证配置值。

        参数:
            key_path (str): 配置键路径
            value: 要验证的值

        返回:
            any: 验证后的值

        副作用:
            无

        异常:
            ValidationError: 当值无效时
        """
        validators = {
            'general.system_font_size': self._validate_font_size,
            'general.reading_font_size': self._validate_font_size,
            'general.max_files': lambda v: int(self._validate_positive_number(v, 1)),
            'general.max_file_size': lambda v: int(self._validate_positive_number(v, 0)),
            'general.allowed_extensions': self._validate_list
        }

        if key_path in validators:
            return validators[key_path](value)

        # 根据设置项类型进行验证
        setting_type = self._get_setting_type(key_path)
        if setting_type:
            if setting_type == "string" and not isinstance(value, str):
                raise ValidationError("值必须是字符串类型")
            elif setting_type == "number" and not isinstance(value, (int, float)):
                raise ValidationError("值必须是数字类型")
            elif setting_type == "boolean" and not isinstance(value, bool):
                raise ValidationError("值必须是布尔类型")
            elif setting_type == "array" and not isinstance(value, list):
                raise ValidationError("值必须是数组类型")

        return value

    def get_setting_info(self, key_path):
        """
        获取设置项信息

        根据键路径获取设置项的完整信息，包括key、type、value。

        参数:
            key_path (str): 配置键路径

        返回:
            dict: 设置项信息，包含key、type、value字段

        副作用:
            无

        异常:
            KeyError: 当键路径不存在时
        """
        parts = key_path.split('.')
        if len(parts) < 2:
            raise KeyError(f"无效的键路径: {key_path}")

        module_name = parts[0]
        setting_key = parts[1]

        # 获取设置值
        value = self.get(key_path)

        # 获取设置类型
        setting_type = self._get_setting_type(key_path)

        return {
            "key": setting_key,
            "type": setting_type,
            "value": value
        }

    def set_setting(self, module_name, setting_info):
        """
        设置设置项

        根据模块名称和设置信息更新设置项。

        参数:
            module_name (str): 模块名称
            setting_info (dict): 设置项信息，包含key、type、value字段

        返回:
            bool: 设置成功返回True，失败返回False

        副作用:
            更新配置值

        异常:
            KeyError: 当模块或设置项不存在时
            ValidationError: 当值无效时
        """
        try:
            key = setting_info.get("key")
            value = setting_info.get("value")
            if not key:
                raise KeyError("设置项key不能为空")

            key_path = f"{module_name}.{key}"
            return self.set(key_path, value)
        except Exception as e:
            debug_log(f"设置设置项失败: {e}")
            return False

    def _deep_copy_config(self):
        """
        深度复制配置字典，处理标准化的设置项数据结构

        返回:
            dict: 配置字典的深拷贝，其中标准化的设置项数据结构已转换为简单值

        副作用:
            无

        异常:
            无
        """
        import copy
        config_copy = copy.deepcopy(self._config)
        
        # 转换标准化的设置项数据结构为简单值
        def convert_config(config):
            if isinstance(config, dict):
                for key, value in config.items():
                    if isinstance(value, dict) and "value" in value:
                        config[key] = value["value"]
                    elif isinstance(value, dict):
                        convert_config(value)
        
        convert_config(config_copy)
        return config_copy

    def reset_to_defaults(self):
        """
        重置所有配置为默认值

        参数:
            无

        返回:
            无

        副作用:
            重置self._config为默认值

        异常:
            无
        """
        self._load_default_config()
        debug_log("配置已重置为默认值")

    def get_config(self, key=None):
        """
        获取配置信息（保持与ConfigManager的向后兼容性）

        如果指定了键，则返回对应配置项的值；否则返回所有配置的字典。

        参数:
            key (str, optional): 配置项的键名

        返回:
            any or dict: 指定配置项的值，或包含所有配置的字典

        副作用:
            无

        异常:
            无
        """
        if key is None:
            return {
                'max_files': self.get('general.max_files'),
                'allowed_extensions': self.get('general.allowed_extensions').copy(),
                'max_file_size': self.get('general.max_file_size')
            }

        key_mapping = {
            'max_files': 'general.max_files',
            'allowed_extensions': 'general.allowed_extensions',
            'max_file_size': 'general.max_file_size'
        }

        if key in key_mapping:
            return self.get(key_mapping[key])

        return None

    def set_config(self, key, value):
        """
        设置配置项的值（保持与ConfigManager的向后兼容性）

        更新指定配置项的值，并进行基本的有效性验证。

        参数:
            key (str): 配置项的键名
            value (any): 新的配置值

        返回:
            bool: 设置成功返回True，失败返回False

        副作用:
            更新配置属性

        异常:
            ValueError: 当值无效时
        """
        key_mapping = {
            'max_files': 'general.max_files',
            'allowed_extensions': 'general.allowed_extensions',
            'max_file_size': 'general.max_file_size'
        }

        if key not in key_mapping:
            return False

        try:
            self.set(key_mapping[key], value)
            return True
        except (KeyError, ValidationError) as e:
            raise ValueError(str(e))

    def validate_file(self, file_path):
        """
        验证文件是否符合要求（保持与ConfigManager的向后兼容性）

        检查文件是否存在、大小是否在限制范围内、扩展名是否被支持。

        参数:
            file_path (str): 要验证的文件路径

        返回:
            tuple: (bool, str) 验证结果和消息，成功为(True, "")，失败为(False, 错误消息)

        副作用:
            无

        异常:
            无
        """
        if not os.path.exists(file_path):
            return False, "文件不存在"

        file_size = os.path.getsize(file_path)
        max_file_size = self.get('general.max_file_size')
        if file_size > max_file_size:
            size_mb = file_size / 1024 / 1024
            max_mb = max_file_size / 1024 / 1024
            return False, f"文件过大: {size_mb:.2f}MB，限制: {max_mb:.2f}MB"

        ext = os.path.splitext(file_path)[1].lower()
        allowed_extensions = self.get('general.allowed_extensions')
        if ext not in allowed_extensions:
            return False, f"不支持的文件格式: {ext}"

        return True, ""
    
    def _on_config_request(self, config_data):
        """
        处理配置请求事件
        
        参数:
            config_data (dict): 配置请求数据，包含key字段
        """
        if not isinstance(config_data, dict):
            return
        
        key = config_data.get('key')
        if not key:
            return
        
        try:
            # 获取配置值
            value = self.get(key)
            # 更新配置数据中的value字段
            config_data['value'] = value
            print(f"SettingsManager: 响应配置请求 - 键: {key} 值: {value}")
        except Exception as e:
            print(f"SettingsManager: 获取配置失败 - 键: {key} 错误: {e}")
