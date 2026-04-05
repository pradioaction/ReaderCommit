# 配置模块基类
import json


class ConfigModule:
    """
    配置模块基类

    所有需要注册到SettingsManager的模块必须继承此类并实现指定的方法。
    """

    def get_module_name(self):
        """
        获取模块名称

        返回:
            str: 模块名称
        """
        raise NotImplementedError("子类必须实现get_module_name方法")

    def fromJson(self, json_str):
        """
        从JSON字符串加载配置

        参数:
            json_str (str): JSON字符串

        返回:
            bool: 加载成功返回True，失败返回False
        """
        raise NotImplementedError("子类必须实现fromJson方法")

    def toJson(self):
        """
        将当前配置序列化为JSON字符串

        返回:
            str: JSON字符串
        """
        raise NotImplementedError("子类必须实现toJson方法")

    def get_initial_settings(self):
        """
        获取初始设置值

        返回:
            dict: 初始设置值字典
        """
        return {}


class GeneralConfigModule(ConfigModule):
    """
    通用配置模块

    包含字体和文件相关的配置。
    """

    def __init__(self):
        """
        初始化通用配置模块
        """
        # 字体配置
        self.font_size = 14
        
        # 文件配置
        self.max_files = 10
        self.allowed_extensions = [".json", ".txt", ".md", ".readhis"]
        self.max_file_size = 10 * 1024 * 1024

    def get_module_name(self):
        """
        获取模块名称

        返回:
            str: 模块名称
        """
        return "general"

    def fromJson(self, json_str):
        """
        从JSON字符串加载配置

        参数:
            json_str (str): JSON字符串

        返回:
            bool: 加载成功返回True，失败返回False
        """
        try:
            data = json.loads(json_str)
            
            # 加载字体配置
            if "font" in data:
                font_data = data["font"]
                if "size" in font_data:
                    self.font_size = font_data["size"]
            
            # 加载文件配置
            if "file" in data:
                file_data = data["file"]
                if "max_files" in file_data:
                    self.max_files = file_data["max_files"]
                if "allowed_extensions" in file_data:
                    self.allowed_extensions = file_data["allowed_extensions"]
                if "max_file_size" in file_data:
                    self.max_file_size = file_data["max_file_size"]
            
            return True
        except Exception as e:
            print(f"从JSON加载配置失败: {e}")
            return False

    def toJson(self):
        """
        将当前配置序列化为JSON字符串

        返回:
            str: JSON字符串
        """
        try:
            data = {
                "font": {
                    "size": self.font_size
                },
                "file": {
                    "max_files": self.max_files,
                    "allowed_extensions": self.allowed_extensions,
                    "max_file_size": self.max_file_size
                }
            }
            return json.dumps(data, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"配置序列化为JSON失败: {e}")
            return "{}"

    def get_initial_settings(self):
        """
        获取初始设置值

        返回:
            dict: 初始设置值字典
        """
        return {
            "font": {
                "size": self.font_size
            },
            "file": {
                "max_files": self.max_files,
                "allowed_extensions": self.allowed_extensions,
                "max_file_size": self.max_file_size
            }
        }
