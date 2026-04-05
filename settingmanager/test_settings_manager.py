# 测试 SettingsManager 类

import unittest
import os
import tempfile
from unittest.mock import patch
from .settings_manager import SettingsManager, ConfigModule, ValidationError


class TestModule(ConfigModule):
    """
    测试模块类，用于测试模块注册功能
    """
    def get_module_name(self):
        return "test_module"

    def fromJson(self, json_str):
        return True

    def toJson(self):
        return '{"test": "value"}'

    def get_initial_settings(self):
        return {
            "test_setting": "initial_value"
        }


class TestSettingsManager(unittest.TestCase):
    """
    测试 SettingsManager 类的功能
    """

    def setUp(self):
        """
        测试前的设置
        """
        # 创建临时目录作为配置目录
        self.temp_dir = tempfile.mkdtemp()
        # 保存原始的 APP_NAME 和 CONFIG_FILENAME
        self.original_app_name = SettingsManager.APP_NAME
        self.original_config_filename = SettingsManager.CONFIG_FILENAME
        # 为每个测试生成唯一的 APP_NAME，避免测试之间共享配置
        import uuid
        self.test_app_name = f"TestQSDReader_{uuid.uuid4().hex[:8]}"
        SettingsManager.APP_NAME = self.test_app_name
        # 创建临时模块配置文件
        self.create_temp_module_config()

    def tearDown(self):
        """
        测试后的清理
        """
        # 恢复原始的 APP_NAME 和 CONFIG_FILENAME
        SettingsManager.APP_NAME = self.original_app_name
        SettingsManager.CONFIG_FILENAME = self.original_config_filename
        # 清理临时目录
        import shutil
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def create_temp_module_config(self):
        """
        创建临时模块配置文件
        """
        import json
        module_config_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "module_config.json")
        # 保存原始模块配置文件
        if os.path.exists(module_config_path):
            import shutil
            self.original_module_config = module_config_path + ".bak"
            shutil.copy2(module_config_path, self.original_module_config)
        # 创建测试模块配置
        test_module_config = {
            "modules": [
                {
                    "name": "font",
                    "settings": [
                        {
                            "key": "size",
                            "type": "number",
                            "value": 14
                        }
                    ]
                },
                {
                    "name": "file",
                    "settings": [
                        {
                            "key": "max_files",
                            "type": "number",
                            "value": 10
                        },
                        {
                            "key": "allowed_extensions",
                            "type": "array",
                            "value": [".json", ".txt", ".md", ".readhis"]
                        },
                        {
                            "key": "max_file_size",
                            "type": "number",
                            "value": 10 * 1024 * 1024
                        }
                    ]
                },
                {
                    "name": "test_module",
                    "settings": [
                        {
                            "key": "test_setting",
                            "type": "string",
                            "value": "default_value"
                        }
                    ]
                }
            ]
        }
        with open(module_config_path, "w", encoding="utf-8") as f:
            json.dump(test_module_config, f, ensure_ascii=False, indent=2)

    def test_initialize(self):
        """
        测试初始化功能
        """
        settings_manager = SettingsManager()
        self.assertIsInstance(settings_manager, SettingsManager)
        # 测试默认配置是否加载
        self.assertEqual(settings_manager.get('font.size'), 14)

    def test_get_and_set(self):
        """
        测试获取和设置配置项
        """
        settings_manager = SettingsManager()
        # 测试获取配置项
        self.assertEqual(settings_manager.get('font.size'), 14)
        # 测试设置配置项
        settings_manager.set('font.size', 16)
        self.assertEqual(settings_manager.get('font.size'), 16)

    def test_validate_config(self):
        """
        测试配置验证功能
        """
        settings_manager = SettingsManager()
        # 测试验证字体大小
        with self.assertRaises(ValidationError):
            settings_manager.set('font.size', 7)  # 小于最小值
        with self.assertRaises(ValidationError):
            settings_manager.set('font.size', 73)  # 大于最大值
        with self.assertRaises(ValidationError):
            settings_manager.set('font.size', "not a number")  # 不是数字
        # 测试验证成功
        settings_manager.set('font.size', 16)
        self.assertEqual(settings_manager.get('font.size'), 16)

    def test_module_registration(self):
        """
        测试模块注册功能
        """
        settings_manager = SettingsManager()
        test_module = TestModule()
        # 测试注册模块
        self.assertTrue(settings_manager.register_module(test_module))
        # 测试获取已注册模块
        registered_modules = settings_manager.get_registered_modules()
        self.assertIn("test_module", registered_modules)
        # 测试注销模块
        self.assertTrue(settings_manager.unregister_module("test_module"))
        registered_modules = settings_manager.get_registered_modules()
        self.assertNotIn("test_module", registered_modules)

    def test_initialization_mechanism(self):
        """
        测试首次初始化机制
        """
        # 首先创建模块
        test_module = TestModule()
        # 模拟配置文件不存在的情况
        with patch('os.path.exists', return_value=False):
            # 模拟 _load_module_config 方法，确保 test_module 被加载
            with patch.object(SettingsManager, '_load_module_config') as mock_load:
                settings_manager = SettingsManager()
                # 手动添加 test_module 到模块配置
                settings_manager._module_config = {
                    "modules": [
                        {
                            "name": "test_module",
                            "settings": [
                                {
                                    "key": "test_setting",
                                    "type": "string",
                                    "value": "default_value"
                                }
                            ]
                        }
                    ]
                }
                # 重新加载默认配置，包含 test_module
                settings_manager._load_default_config()
                # 注册模块
                settings_manager.register_module(test_module)
                # 触发初始化机制
                settings_manager._initialize_modules()
                # 测试初始设置是否被应用
                self.assertEqual(settings_manager.get('test_module.test_setting'), "initial_value")

    def test_save_and_load_config(self):
        """
        测试保存和加载配置
        """
        settings_manager = SettingsManager()
        # 修改配置
        settings_manager.set('font.size', 18)
        # 保存配置
        self.assertTrue(settings_manager.save_config())
        # 创建新的 SettingsManager 实例，应该加载保存的配置
        new_settings_manager = SettingsManager()
        self.assertEqual(new_settings_manager.get('font.size'), 18)

    def test_get_setting_info(self):
        """
        测试获取设置项信息
        """
        settings_manager = SettingsManager()
        setting_info = settings_manager.get_setting_info('font.size')
        self.assertEqual(setting_info['key'], 'size')
        self.assertEqual(setting_info['type'], 'number')
        self.assertEqual(setting_info['value'], 14)

    def test_set_setting(self):
        """
        测试设置设置项
        """
        settings_manager = SettingsManager()
        # 测试设置设置项
        setting_info = {
            "key": "size",
            "type": "number",
            "value": 20
        }
        self.assertTrue(settings_manager.set_setting('font', setting_info))
        self.assertEqual(settings_manager.get('font.size'), 20)

    def test_reset_to_defaults(self):
        """
        测试重置为默认值
        """
        settings_manager = SettingsManager()
        # 修改配置
        settings_manager.set('font.size', 20)
        self.assertEqual(settings_manager.get('font.size'), 20)
        # 重置为默认值
        settings_manager.reset_to_defaults()
        self.assertEqual(settings_manager.get('font.size'), 14)

    def test_backward_compatibility(self):
        """
        测试向后兼容性
        """
        settings_manager = SettingsManager()
        # 测试 get_config 方法
        config = settings_manager.get_config()
        self.assertIn('max_files', config)
        self.assertIn('allowed_extensions', config)
        self.assertIn('max_file_size', config)
        # 测试 set_config 方法
        self.assertTrue(settings_manager.set_config('max_files', 15))
        self.assertEqual(settings_manager.get_config('max_files'), 15)

    def test_validate_file(self):
        """
        测试文件验证功能
        """
        settings_manager = SettingsManager()
        # 创建临时文件
        with tempfile.NamedTemporaryFile(suffix=".txt", delete=False) as f:
            temp_file = f.name
        try:
            # 测试文件验证
            valid, message = settings_manager.validate_file(temp_file)
            self.assertTrue(valid)
            self.assertEqual(message, "")
        finally:
            os.unlink(temp_file)


if __name__ == '__main__':
    unittest.main()
