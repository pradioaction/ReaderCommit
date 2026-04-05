import unittest
from settingmanager import GeneralConfigModule


class TestGeneralConfigModule(unittest.TestCase):
    """
    测试通用配置模块
    """

    def setUp(self):
        """
        设置测试环境
        """
        self.config_module = GeneralConfigModule()

    def test_get_module_name(self):
        """
        测试获取模块名称
        """
        self.assertEqual(self.config_module.get_module_name(), "general")

    def test_initial_settings(self):
        """
        测试初始设置
        """
        initial_settings = self.config_module.get_initial_settings()
        self.assertIn("font", initial_settings)
        self.assertIn("file", initial_settings)
        self.assertEqual(initial_settings["font"]["size"], 14)
        self.assertEqual(initial_settings["file"]["max_files"], 10)
        self.assertEqual(initial_settings["file"]["allowed_extensions"], [".json", ".txt", ".md", ".readhis"])
        self.assertEqual(initial_settings["file"]["max_file_size"], 10 * 1024 * 1024)

    def test_to_json(self):
        """
        测试配置序列化
        """
        json_str = self.config_module.toJson()
        self.assertIn("font", json_str)
        self.assertIn("file", json_str)
        self.assertIn("size", json_str)
        self.assertIn("max_files", json_str)

    def test_from_json(self):
        """
        测试从JSON加载配置
        """
        test_json = '''
        {
            "font": {
                "size": 16
            },
            "file": {
                "max_files": 20,
                "allowed_extensions": [".txt", ".md"],
                "max_file_size": 20971520
            }
        }
        '''
        result = self.config_module.fromJson(test_json)
        self.assertTrue(result)
        self.assertEqual(self.config_module.font_size, 16)
        self.assertEqual(self.config_module.max_files, 20)
        self.assertEqual(self.config_module.allowed_extensions, [".txt", ".md"])
        self.assertEqual(self.config_module.max_file_size, 20971520)

    def test_edge_cases(self):
        """
        测试边界情况
        """
        # 测试无效的JSON
        invalid_json = "invalid json"
        result = self.config_module.fromJson(invalid_json)
        self.assertFalse(result)

        # 测试空JSON
        empty_json = "{}"
        result = self.config_module.fromJson(empty_json)
        self.assertTrue(result)
        # 确保默认值保持不变
        self.assertEqual(self.config_module.font_size, 14)


if __name__ == '__main__':
    unittest.main()
