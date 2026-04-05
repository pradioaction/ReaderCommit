import os
import sys
import tempfile
import unittest
import json

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from BookItem.data_manager import ConfigManager, FileLogger, DataManager


class TestConfigManager(unittest.TestCase):
    """测试配置管理器"""
    
    def setUp(self):
        self.temp_config = tempfile.mktemp(suffix='.json')
        self.config = ConfigManager(self.temp_config)
    
    def tearDown(self):
        if os.path.exists(self.temp_config):
            os.remove(self.temp_config)
    
    def test_default_config(self):
        """测试默认配置"""
        self.assertEqual(self.config.max_files, 10)
        self.assertIn('.txt', self.config.allowed_extensions)
        self.assertEqual(self.config.max_file_size, 10 * 1024 * 1024)
    
    def test_set_config(self):
        """测试设置配置"""
        self.assertTrue(self.config.set_config('max_files', 20))
        self.assertEqual(self.config.max_files, 20)
        
        with self.assertRaises(ValueError):
            self.config.set_config('max_files', 0)
    
    def test_add_allowed_extension(self):
        """测试添加扩展名"""
        self.assertTrue(self.config.add_allowed_extension('docx'))
        self.assertIn('.docx', self.config.allowed_extensions)
    
    def test_validate_file(self):
        """测试文件验证"""
        with tempfile.NamedTemporaryFile(mode='w', suffix='.txt', delete=False) as f:
            f.write('test')
            test_file = f.name
        
        try:
            valid, msg = self.config.validate_file(test_file)
            self.assertTrue(valid)
            
            valid, msg = self.config.validate_file('nonexistent.txt')
            self.assertFalse(valid)
        finally:
            if os.path.exists(test_file):
                os.remove(test_file)
    
    def test_save_and_load_config(self):
        """测试配置保存和加载"""
        self.config.set_config('max_files', 15)
        self.config.set_config('max_threads', 8)
        self.assertTrue(self.config.save_config())
        
        new_config = ConfigManager(self.temp_config)
        self.assertEqual(new_config.max_files, 15)
        self.assertEqual(new_config.max_threads, 8)


class TestFileLogger(unittest.TestCase):
    """测试日志记录器"""
    
    def setUp(self):
        self.temp_log = tempfile.mktemp(suffix='.log')
        self.logger = FileLogger(self.temp_log)
    
    def tearDown(self):
        try:
            for handler in self.logger.logger.handlers[:]:
                handler.close()
                self.logger.logger.removeHandler(handler)
            if os.path.exists(self.temp_log):
                os.remove(self.temp_log)
        except:
            pass
    
    def test_log_creation(self):
        """测试日志文件创建"""
        self.assertTrue(os.path.exists(self.temp_log))
    
    def test_log_info(self):
        """测试信息日志"""
        test_message = "Test info message"
        self.logger.log_info(test_message)
        
        for handler in self.logger.logger.handlers[:]:
            handler.flush()
            handler.close()
        
        if os.path.exists(self.temp_log):
            with open(self.temp_log, 'r', encoding='utf-8') as f:
                content = f.read()
                self.assertIn(test_message, content)


class TestDataManager(unittest.TestCase):
    """测试数据管理器"""
    
    def setUp(self):
        from PyQt5.QtWidgets import QApplication
        self.app = QApplication.instance()
        if self.app is None:
            self.app = QApplication(sys.argv)
        
        self.data_manager = DataManager()
        self.temp_files = []
    
    def tearDown(self):
        self.data_manager.close_all_files()
        self.data_manager.cleanup()
        
        for file_path in self.temp_files:
            if os.path.exists(file_path):
                os.remove(file_path)
            readhis_path = os.path.splitext(file_path)[0] + '.readhis'
            if os.path.exists(readhis_path):
                os.remove(readhis_path)
    
    def create_test_file(self, content='test content\nline 2\nline 3', suffix='.txt'):
        """创建测试文件"""
        with tempfile.NamedTemporaryFile(mode='w', suffix=suffix, delete=False, encoding='utf-8') as f:
            f.write(content)
            file_path = f.name
        
        self.temp_files.append(file_path)
        return file_path
    
    def test_create_new_book(self):
        """测试创建新书籍"""
        result = self.data_manager.create_new_book()
        self.assertTrue(result)
        self.assertIsNotNone(self.data_manager.get_current_file_path())
    
    def test_load_text_file(self):
        """测试加载文本文件"""
        test_file = self.create_test_file()
        result = self.data_manager.load_text_file_sync(test_file)
        self.assertTrue(result)
        
        book_model = self.data_manager.get_current_book_model()
        self.assertIsNotNone(book_model)
    
    def test_load_multiple_files(self):
        """测试批量加载文件"""
        files = [
            self.create_test_file(content='file 1', suffix='.txt'),
            self.create_test_file(content='file 2', suffix='.md'),
            self.create_test_file(content='file 3', suffix='.txt')
        ]
        
        success_count = 0
        for file_path in files:
            if self.data_manager.load_text_file_sync(file_path):
                success_count += 1
        
        self.assertEqual(success_count, 3)
        
        open_files = self.data_manager.get_open_files()
        self.assertEqual(len(open_files), 3)
    
    def test_switch_to_file(self):
        """测试切换文件"""
        file1 = self.create_test_file(content='file 1')
        file2 = self.create_test_file(content='file 2')
        
        self.data_manager.load_text_file_sync(file1)
        self.data_manager.load_text_file_sync(file2)
        
        self.assertEqual(self.data_manager.get_current_file_path(), file2)
        
        result = self.data_manager.switch_to_file(file1)
        self.assertTrue(result)
        self.assertEqual(self.data_manager.get_current_file_path(), file1)
    
    def test_close_file(self):
        """测试关闭文件"""
        test_file = self.create_test_file()
        self.data_manager.load_text_file_sync(test_file)
        
        open_files = self.data_manager.get_open_files()
        self.assertIn(test_file, open_files)
        
        result = self.data_manager.close_file(test_file)
        self.assertTrue(result)
        
        open_files = self.data_manager.get_open_files()
        self.assertNotIn(test_file, open_files)
    
    def test_save_current_data(self):
        """测试保存数据"""
        test_file = self.create_test_file()
        self.data_manager.load_text_file_sync(test_file)
        
        result = self.data_manager.save_current_data()
        self.assertTrue(result)
        
        readhis_path = os.path.splitext(test_file)[0] + '.readhis'
        self.assertTrue(os.path.exists(readhis_path))
    
    def test_get_book_model(self):
        """测试获取指定文件的BookModel"""
        test_file = self.create_test_file()
        self.data_manager.load_text_file_sync(test_file)
        
        book_model = self.data_manager.get_book_model(test_file)
        self.assertIsNotNone(book_model)


if __name__ == '__main__':
    unittest.main()
