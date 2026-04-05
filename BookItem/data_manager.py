import json
import os
import sys
from PyQt5.QtCore import QObject, pyqtSignal
from .book_item import BookItem
from .book_model import BookModel
from .uuid_utils import is_time_based_uuid
from settingmanager import SettingsManager


def normalize_path(path):
    """
    规范化文件路径，确保路径分隔符统一，并且消除相对路径部分
    
    参数:
        path (str): 原始文件路径
        
    返回:
        str: 规范化后的文件路径
    """
    if path:
        # 统一转换为操作系统的标准路径
        path = os.path.normpath(path)
        # 转换为绝对路径
        path = os.path.abspath(path)
    return path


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


class ConfigManager:
    """
    配置管理器类
    
    该类负责管理应用程序的配置参数，包括最大文件数、允许的文件扩展名
    和最大文件大小限制等。提供配置的获取、设置和文件验证功能。
    
    核心特性:
        - 管理应用配置参数
        - 提供配置的获取和设置接口
        - 支持文件验证功能
        - 与SettingsManager集成，保持向后兼容性
    """
    
    def __init__(self):
        """
        初始化ConfigManager实例
        
        参数:
            无
            
        副作用:
            初始化SettingsManager实例
            
        异常:
            无
        """
        self.settings_manager = SettingsManager()
    
    def get_config(self, key=None):
        """
        获取配置信息
        
        如果指定了键，则返回对应配置项的值；否则返回所有配置的字典副本。
        
        参数:
            key (str, optional): 配置项的键名，如'max_files'、'allowed_extensions'等
            
        返回:
            any or dict: 指定配置项的值，或包含所有配置的字典
            
        副作用:
            无
            
        异常:
            无
        """
        if key:
            return self.settings_manager.get_config(key)
        return self.settings_manager.get_config()
    
    def set_config(self, key, value):
        """
        设置配置项的值
        
        更新指定配置项的值，并进行基本的有效性验证。
        
        参数:
            key (str): 配置项的键名
            value (any): 新的配置值
            
        返回:
            bool: 设置成功返回True，失败返回False
            
        副作用:
            更新配置属性
            
        异常:
            ValueError: 当值无效时抛出（如max_files < 1或max_file_size < 0）
        """
        return self.settings_manager.set_config(key, value)
    
    def validate_file(self, file_path):
        """
        验证文件是否符合要求
        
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
        return self.settings_manager.validate_file(file_path)
    
    @property
    def max_files(self):
        """
        获取最大文件数量
        
        返回:
            int: 最大文件数量
        """
        return self.settings_manager.get('general.max_files')
    
    @property
    def allowed_extensions(self):
        """
        获取允许的文件扩展名
        
        返回:
            list: 允许的文件扩展名列表
        """
        return self.settings_manager.get('general.allowed_extensions')
    
    @property
    def max_file_size(self):
        """
        获取最大文件大小
        
        返回:
            int: 最大文件大小（字节）
        """
        return self.settings_manager.get('general.max_file_size')


class FileError(Exception):
    """
    文件操作错误异常类
    
    用于表示文件操作过程中发生的错误。
    """
    pass


class DataManager(QObject):
    """
    数据管理器类，继承自QObject
    
    该类是应用程序的数据管理层核心，负责控制BookItem和BookModel的生成、销毁，
    以及数据的注入、获取、加载和保存。支持多文件同时打开和切换，
    并提供书签管理功能。
    
    核心特性:
        - 管理多文件的打开、关闭和切换
        - 处理文本文件的加载和解析
        - 管理readhis格式的用户数据持久化
        - 提供书签管理功能
        - 通过Qt信号与UI层通信
    """
    
    data_loaded = pyqtSignal(str)
    data_saved = pyqtSignal(str)
    error_occurred = pyqtSignal(str)
    loading_progress = pyqtSignal(int, int)
    file_opened = pyqtSignal(str)
    file_closed = pyqtSignal(str)
    file_switched = pyqtSignal(str, str)
    all_files_closed = pyqtSignal()  # 所有文件关闭信号
    bookmarks_updated = pyqtSignal(str)  # 书签更新信号
    file_modified = pyqtSignal(str, bool)  # 文件修改状态信号
    
    def __init__(self, parent=None):
        """
        初始化DataManager实例
        
        参数:
            parent (QObject, optional): 父对象，默认为None
            
        副作用:
            初始化配置管理器、打开文件字典和当前文件路径
            
        异常:
            无
        """
        super().__init__(parent)
        self.config = ConfigManager()
        
        self.open_files = {}
        self.current_file_path = None
        self.dirty_files = {}  # 跟踪未保存状态的字典
    
    def create_new_book(self):
        """
        创建一个新的书籍（保持向后兼容性）
        
        创建一个空的BookItem和对应的BookModel，并将其设置为当前文件。
        
        参数:
            无
            
        返回:
            bool: 创建成功返回True，失败返回False
            
        副作用:
            创建新的BookItem和BookModel，更新open_files和current_file_path
            
        异常:
            无
        """
        try:
            self.current_file_path = None
            book_item = BookItem()
            book_model = BookModel(book_item)
            bookmarks = []
            temp_key = "temp_" + str(id(book_item))
            self.open_files[temp_key] = (book_item, book_model, bookmarks)
            self.current_file_path = temp_key
            return True
        except Exception as e:
            self.error_occurred.emit(f"创建新书籍失败: {e}")
            return False
    
    def load_readhis_file(self, file_path):
        """
        专门加载.readhis文件
        
        参数:
            file_path (str): .readhis文件路径
            
        返回:
            bool: 加载成功返回True，失败返回False
            
        副作用:
            可能更新open_files字典、current_file_path，发出相关信号
            
        异常:
            无（异常被捕获并通过error_occurred信号发送）
        """
        try:
            debug_log(f"=== load_readhis_file 开始 ===")
            debug_log(f"输入文件路径: {file_path}")
            
            file_path = normalize_path(file_path)
            debug_log(f"规范化后文件路径: {file_path}")
            
            if file_path in self.open_files:
                debug_log("文件已打开，切换到该文件")
                self.switch_to_file(file_path)
                return True
            
            if len(self.open_files) >= self.config.max_files:
                self.error_occurred.emit(f"已达到最大文件数量限制: {self.config.max_files}")
                return False
            
            debug_log("加载readhis文件...")
            book_item = BookItem()
            loaded_book_item, bookmarks = self._load_readhis(file_path, book_item)
            
            if not loaded_book_item:
                self.error_occurred.emit("无法解析.readhis文件")
                return False
            
            book_item = loaded_book_item
            book_model = BookModel(book_item)
            
            self.open_files[file_path] = (book_item, book_model, bookmarks)
            
            old_path = self.current_file_path
            self.current_file_path = file_path
            
            debug_log("数据加载完成，发出信号")
            self.file_opened.emit(file_path)
            if old_path != file_path:
                self.file_switched.emit(old_path, file_path)
            self.data_loaded.emit(file_path)
            return True
        except Exception as e:
            debug_log(f"加载.readhis文件时发生异常: {e}")
            import traceback
            traceback.print_exc()
            self.error_occurred.emit(f"加载.readhis文件失败: {e}")
            return False
    
    def load_text_file(self, file_path):
        """
        加载文本文件（支持多文件）
        
        加载指定的文本文件，将其解析为BookItem结构，创建对应的BookModel。
        如果文件已存在则切换到该文件。同时查找并加载对应的.readhis文件。
        
        参数:
            file_path (str): 要加载的文件路径
            
        返回:
            bool: 加载成功返回True，失败返回False
            
        副作用:
            可能更新open_files字典、current_file_path，发出相关信号
            
        异常:
            无（异常被捕获并通过error_occurred信号发送）
        """
        try:
            debug_log(f"=== load_text_file 开始 ===")
            debug_log(f"输入文件路径: {file_path}")
            
            # 规范化文件路径
            file_path = normalize_path(file_path)
            debug_log(f"规范化后文件路径: {file_path}")
            
            # 检查是否是.readhis文件
            if file_path.lower().endswith('.readhis'):
                debug_log("检测到.readhis文件，调用专用加载方法")
                return self.load_readhis_file(file_path)
            
            debug_log(f"开始加载文件: {file_path}")
            
            debug_log("验证文件...")
            valid, msg = self.config.validate_file(file_path)
            if not valid:
                self.error_occurred.emit(msg)
                return False
            
            if file_path in self.open_files:
                debug_log("文件已打开，切换到该文件")
                self.switch_to_file(file_path)
                return True
            
            if len(self.open_files) >= self.config.max_files:
                self.error_occurred.emit(f"已达到最大文件数量限制: {self.config.max_files}")
                return False
            
            file_size = os.path.getsize(file_path)
            debug_log(f"文件大小: {file_size / 1024 / 1024:.2f} MB")
            
            debug_log("正在读取文件内容...")
            with open(file_path, 'r', encoding='utf-8') as f:
                text_content = f.read()
            debug_log(f"文件读取完成，字符数: {len(text_content)}")
            
            debug_log("创建新的BookItem...")
            book_item = BookItem()
            debug_log("BookItem创建完成")
            
            debug_log("开始处理文本...")
            self._process_text(text_content, book_item)
            debug_log("文本处理完成")
            
            debug_log("创建BookModel...")
            book_model = BookModel(book_item)
            debug_log("BookModel创建完成")
            
            debug_log("查找readhis文件...")
            readhis_path = self._get_readhis_path(file_path)
            bookmarks = []
            if os.path.exists(readhis_path):
                debug_log(f"找到readhis文件: {readhis_path}")
                loaded_book_item, bookmarks = self._load_readhis(readhis_path, book_item)
                if loaded_book_item:
                    book_item = loaded_book_item
                    book_model = BookModel(book_item)
            else:
                debug_log("未找到readhis文件")
            
            # 添加调试信息：添加到 open_files 之前
            debug_log(f"添加文件到 open_files，当前 open_files 有 {len(self.open_files)} 个文件")
            for key in self.open_files.keys():
                debug_log(f"  - {key}")
            
            self.open_files[file_path] = (book_item, book_model, bookmarks)
            
            # 添加调试信息：添加到 open_files 之后
            debug_log(f"添加文件后，open_files 有 {len(self.open_files)} 个文件")
            for key in self.open_files.keys():
                debug_log(f"  - {key}")
            
            old_path = self.current_file_path
            self.current_file_path = file_path
            
            debug_log("数据加载完成，发出信号")
            self.file_opened.emit(file_path)
            if old_path != file_path:
                self.file_switched.emit(old_path, file_path)
            self.data_loaded.emit(file_path)
            return True
        except Exception as e:
            debug_log(f"加载文件时发生异常: {e}")
            import traceback
            traceback.print_exc()
            self.error_occurred.emit(f"加载文件失败: {e}")
            return False
    
    def load_multiple_files(self, file_paths):
        """
        批量加载多个文件
        
        依次加载给定的文件路径列表中的所有文件。
        
        参数:
            file_paths (list): 要加载的文件路径列表
            
        返回:
            int: 成功加载的文件数量
            
        副作用:
            可能更新open_files字典、current_file_path，发出相关信号
            
        异常:
            无
        """
        success_count = 0
        total = len(file_paths)
        
        for idx, file_path in enumerate(file_paths):
            debug_log(f"批量加载进度: {idx + 1}/{total}")
            if self.load_text_file(file_path):
                success_count += 1
        
        return success_count
    
    def switch_to_file(self, file_path):
        """
        切换到指定文件
        
        将当前活动文件切换到已打开的指定文件。
        
        参数:
            file_path (str): 要切换到的文件路径
            
        返回:
            bool: 切换成功返回True，失败返回False
            
        副作用:
            更新current_file_path，发出file_switched和data_loaded信号
            
        异常:
            无
        """
        try:
            # 规范化文件路径
            file_path = normalize_path(file_path)
            
            debug_log(f"尝试切换到文件: {file_path}")
            debug_log(f"当前 open_files 内容:")
            for key in self.open_files.keys():
                debug_log(f"  - {key}")
            
            if file_path not in self.open_files:
                self.error_occurred.emit(f"文件未打开: {file_path}")
                return False
            
            if file_path == self.current_file_path:
                debug_log("已经是当前文件，无需切换")
                return True
            
            old_path = self.current_file_path
            self.current_file_path = file_path
            
            debug_log(f"从 {old_path} 切换到 {file_path}")
            
            self.file_switched.emit(old_path, file_path)
            self.data_loaded.emit(file_path)
            return True
        except Exception as e:
            self.error_occurred.emit(f"切换文件失败: {e}")
            import traceback
            traceback.print_exc()
            return False
    
    def close_file(self, file_path=None):
        """
        关闭指定文件（默认为当前文件）
        
        关闭指定的已打开文件，并清理相关资源。如果关闭的是当前文件，
        会自动切换到其他打开的文件。
        
        参数:
            file_path (str, optional): 要关闭的文件路径，默认为当前文件
            
        返回:
            bool: 关闭成功返回True，失败返回False
            
        副作用:
            从open_files中移除文件，可能更新current_file_path，发出相关信号
            
        异常:
            无
        """
        try:
            if file_path is None:
                file_path = self.current_file_path
            else:
                # 规范化文件路径
                file_path = normalize_path(file_path)
            
            # 保存要关闭的文件路径
            closing_file_path = file_path
            
            # 添加调试信息
            debug_log(f"尝试关闭文件: {closing_file_path}")
            debug_log(f"当前 open_files 内容:")
            for key in self.open_files.keys():
                debug_log(f"  - {key}")
            
            if closing_file_path not in self.open_files:
                self.error_occurred.emit(f"文件未打开: {closing_file_path}")
                return False
            
            # 先检查是否需要切换文件（在删除之前）
            need_switch = (closing_file_path == self.current_file_path)
            next_file_path = None
            
            if need_switch and self.open_files:
                # 找到下一个文件路径（跳过要关闭的文件）
                for path in self.open_files.keys():
                    if path != closing_file_path:
                        next_file_path = path
                        break
            
            # 现在删除文件
            del self.open_files[closing_file_path]
            self.file_closed.emit(closing_file_path)
            
            # 添加调试信息
            debug_log(f"关闭文件后，open_files 有 {len(self.open_files)} 个文件")
            for key in self.open_files.keys():
                debug_log(f"  - {key}")
            
            # 如果需要切换文件
            if need_switch:
                if next_file_path:
                    self.current_file_path = next_file_path
                    self.file_switched.emit(closing_file_path, next_file_path)
                    self.data_loaded.emit(next_file_path)
                else:
                    self.current_file_path = None
                    # 所有文件已关闭，发出信号
                    debug_log("所有文件已关闭")
                    self.all_files_closed.emit()
            
            return True
        except Exception as e:
            self.error_occurred.emit(f"关闭文件失败: {e}")
            import traceback
            traceback.print_exc()
            return False
    
    def get_open_files(self):
        """
        获取所有打开的文件列表
        
        参数:
            无
            
        返回:
            list: 所有已打开文件的路径列表
            
        副作用:
            无
            
        异常:
            无
        """
        return list(self.open_files.keys())
    
    def _process_text(self, text_content, book_item):
        """
        处理文本：分段和分句（优化版本）
        
        将原始文本内容解析为段落和句子结构，并添加到BookItem中。
        使用正则表达式进行高效的分句处理。
        
        参数:
            text_content (str): 原始文本内容
            book_item (BookItem): 要填充的书籍对象
            
        返回:
            无
            
        副作用:
            向book_item添加段落和句子，发出loading_progress信号
            
        异常:
            无
        """
        try:
            import re
            
            debug_log("开始分割段落...")
            paragraphs = text_content.split('\n')
            total_paragraphs = len(paragraphs)
            debug_log(f"段落分割完成，共 {total_paragraphs} 段")
            
            sentence_pattern = re.compile(r'[^。！？.!?]*[。！？.!?]+')
            debug_log("开始处理段落...")
            
            total_sentences = 0
            for idx, paragraph_text in enumerate(paragraphs):
                if idx % 100 == 0:
                    debug_log(f"处理进度: {idx + 1}/{total_paragraphs}")
                    self.loading_progress.emit(idx + 1, total_paragraphs)
                
                paragraph_text = paragraph_text.strip()
                if not paragraph_text:
                    continue
                
                paragraph = book_item.add_paragraph()
                
                sentences = sentence_pattern.findall(paragraph_text)
                
                if not sentences:
                    sentences = [paragraph_text]
                else:
                    last_match = sentence_pattern.search(paragraph_text)
                    if last_match:
                        end_pos = last_match.end()
                        if end_pos < len(paragraph_text):
                            remaining = paragraph_text[end_pos:].strip()
                            if remaining:
                                sentences.append(remaining)
                
                for sentence in sentences:
                    sentence = sentence.strip()
                    if sentence:
                        paragraph.add_sentence(sentence)
                        total_sentences += 1
            
            debug_log(f"段落处理完成，共 {total_sentences} 个句子")
            self.loading_progress.emit(total_paragraphs, total_paragraphs)
        except Exception as e:
            debug_log(f"处理文本时出错: {e}")
            import traceback
            traceback.print_exc()
    
    def _get_readhis_path(self, file_path):
        """
        获取对应的readhis文件路径
        
        将原始文件路径的扩展名替换为.readhis。
        
        参数:
            file_path (str): 原始文件路径
            
        返回:
            str: 对应的.readhis文件路径
            
        副作用:
            无
            
        异常:
            无
        """
        base_path, _ = os.path.splitext(file_path)
        return f"{base_path}.readhis"
    
    def _load_readhis(self, readhis_path, current_book_item):
        """
        加载readhis文件
        
        从.readhis文件中加载保存的BookItem数据和书签数据。
        
        参数:
            readhis_path (str): .readhis文件的路径
            current_book_item (BookItem): 当前的书籍对象（用于比对UUID）
            
        返回:
            tuple: (BookItem or None, list) 加载的书籍对象和书签列表
            
        副作用:
            无
            
        异常:
            无（异常被捕获）
        """
        try:
            with open(readhis_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            loaded_book_item = None
            bookmarks = []
            
            if 'book_item' in data:
                book_data = data['book_item']
                if 'uuid' in book_data:
                    if is_time_based_uuid(book_data['uuid']):
                        loaded_book_item = BookItem.from_json(book_data)
            
            if 'bookmarks' in data:
                bookmarks = data['bookmarks']
            
            return loaded_book_item, bookmarks
        except Exception as e:
            print(f"加载readhis文件时出错: {e}")
            return None, []
    
    def save_current_data(self):
        """
        保存当前数据到readhis文件
        
        将当前打开文件的BookItem和书签数据保存到对应的.readhis文件中。
        
        参数:
            无
            
        返回:
            bool: 保存成功返回True，失败返回False
            
        副作用:
            写入.readhis文件，发出data_saved信号
            
        异常:
            无
        """
        try:
            if not self.current_file_path or self.current_file_path not in self.open_files:
                self.error_occurred.emit("没有打开的文件")
                return False
            
            if self.current_file_path.startswith("temp_"):
                self.error_occurred.emit("临时文件无法保存")
                return False
            
            book_item, book_model, bookmarks = self.open_files[self.current_file_path]
            
            readhis_path = self._get_readhis_path(self.current_file_path)
            
            save_data = {
                'book_item': book_item.to_json() if book_item else None,
                'bookmarks': bookmarks
            }
            
            with open(readhis_path, 'w', encoding='utf-8') as f:
                json.dump(save_data, f, ensure_ascii=False, indent=2)
            
            self.data_saved.emit(readhis_path)
            self.mark_file_clean()
            return True
        except Exception as e:
            self.error_occurred.emit(f"保存数据失败: {e}")
            return False
    
    def add_bookmark(self, bookmark_info):
        """
        添加书签
        
        为当前文件添加一个新书签，保存句子UUID、段落UUID、文本内容和选择范围等信息。
        
        参数:
            bookmark_info (dict): 包含书签信息的字典，需包含：
                - sentence_uuid: 对应句子的UUID
                - paragraph_uuid: 所属段落的UUID
                - text: 当前选中的文本内容
                - selection_start: 文本在本句中的开始位置
                - selection_end: 文本在本句中的结束位置
                - index_row: 索引行号
                - index_column: 索引列号
            
        返回:
            bool: 添加成功返回True，失败返回False
            
        副作用:
            向当前文件的书签列表添加新书签，并发出bookmarks_updated信号
        """
        try:
            if not self.current_file_path or self.current_file_path not in self.open_files:
                self.error_occurred.emit("没有打开的文件")
                return False
            
            book_item, book_model, bookmarks = self.open_files[self.current_file_path]
            
            # 为书签添加唯一标识符和创建时间
            import uuid
            import time
            bookmark_info['bookmark_uuid'] = str(uuid.uuid4())
            bookmark_info['created_at'] = time.time()
            
            bookmarks.append(bookmark_info)
            self.bookmarks_updated.emit(self.current_file_path)
            self.mark_file_dirty()
            return True
        except Exception as e:
            self.error_occurred.emit(f"添加书签失败: {e}")
            import traceback
            traceback.print_exc()
            return False
    
    def get_bookmarks(self):
        """
        获取当前文件的所有书签
        
        参数:
            无
            
        返回:
            list: 当前文件的书签列表
            
        副作用:
            无
            
        异常:
            无
        """
        if not self.current_file_path or self.current_file_path not in self.open_files:
            return []
        _, _, bookmarks = self.open_files[self.current_file_path]
        return bookmarks
    
    def remove_bookmark(self, bookmark_uuid):
        """
        删除指定的书签
        
        参数:
            bookmark_uuid (str): 要删除的书签UUID
            
        返回:
            bool: 删除成功返回True，失败返回False
            
        副作用:
            从当前文件的书签列表中删除书签，并发出bookmarks_updated信号
        """
        try:
            if not self.current_file_path or self.current_file_path not in self.open_files:
                self.error_occurred.emit("没有打开的文件")
                return False
            
            book_item, book_model, bookmarks = self.open_files[self.current_file_path]
            
            # 查找并删除书签
            for i, bookmark in enumerate(bookmarks):
                if bookmark.get('bookmark_uuid') == bookmark_uuid:
                    bookmarks.pop(i)
                    self.bookmarks_updated.emit(self.current_file_path)
                    return True
            
            self.error_occurred.emit("未找到指定的书签")
            return False
        except Exception as e:
            self.error_occurred.emit(f"删除书签失败: {e}")
            import traceback
            traceback.print_exc()
            return False
    
    def get_current_book_model(self):
        """
        获取当前的BookModel（保持向后兼容性）
        
        参数:
            无
            
        返回:
            BookModel or None: 当前文件的BookModel对象
            
        副作用:
            无
            
        异常:
            无
        """
        if not self.current_file_path or self.current_file_path not in self.open_files:
            return None
        _, book_model, _ = self.open_files[self.current_file_path]
        return book_model
    
    def get_current_book_item(self):
        """
        获取当前的BookItem（保持向后兼容性）
        
        参数:
            无
            
        返回:
            BookItem or None: 当前文件的BookItem对象
            
        副作用:
            无
            
        异常:
            无
        """
        if not self.current_file_path or self.current_file_path not in self.open_files:
            return None
        book_item, _, _ = self.open_files[self.current_file_path]
        return book_item
    
    def get_current_file_path(self):
        """
        获取当前文件路径（保持向后兼容性）
        
        参数:
            无
            
        返回:
            str or None: 当前文件的路径
            
        副作用:
            无
            
        异常:
            无
        """
        return self.current_file_path
    
    def mark_file_dirty(self, file_path=None):
        """
        标记文件为未保存状态
        
        参数:
            file_path (str, optional): 文件路径，默认为当前文件
            
        返回:
            无
            
        副作用:
            更新dirty_files字典，发出file_modified信号
        """
        if file_path is None:
            file_path = self.current_file_path
        if file_path and file_path in self.open_files:
            file_path = normalize_path(file_path)
            self.dirty_files[file_path] = True
            self.file_modified.emit(file_path, True)
    
    def mark_file_clean(self, file_path=None):
        """
        清除文件的未保存状态
        
        参数:
            file_path (str, optional): 文件路径，默认为当前文件
            
        返回:
            无
            
        副作用:
            更新dirty_files字典，发出file_modified信号
        """
        if file_path is None:
            file_path = self.current_file_path
        if file_path:
            file_path = normalize_path(file_path)
            if file_path in self.dirty_files:
                del self.dirty_files[file_path]
            self.file_modified.emit(file_path, False)
    
    def destroy_current_book(self):
        """
        销毁当前书籍（保持向后兼容性）
        
        关闭当前打开的文件。
        
        参数:
            无
            
        返回:
            bool: 关闭成功返回True，失败返回False
            
        副作用:
            同close_file()
            
        异常:
            无
        """
        return self.close_file()
    
    def add_annotation(self, book_uuid, paragraph_uuid, sentence_uuid, annotation_text, service_type):
        """
        添加注解数据
        
        接收来自翻译模块的注解数据，并将其路由到指定的BookItem实例
        
        参数:
            book_uuid (str): 书籍UUID
            paragraph_uuid (str): 段落UUID
            sentence_uuid (str): 句子UUID
            annotation_text (str): 注解文本
            service_type (str): 翻译服务类型
            
        返回:
            bool: 添加成功返回True，失败返回False
        """
        print(f"DataManager: 收到注解数据 - 服务: {service_type} 书籍UUID: {book_uuid} 段落UUID: {paragraph_uuid} 句子UUID: {sentence_uuid} 注解: {annotation_text[:50]}...")
        
        try:
            # 遍历所有打开的文件
            for file_path, (book_item, book_model, bookmarks) in self.open_files.items():
                # 检查书籍UUID是否匹配
                if book_item.get_uuid() == book_uuid:
                    print(f"DataManager: 找到匹配的书籍 - 文件路径: {file_path}")
                    # 找到对应的句子并添加注解
                    for paragraph in book_item.get_paragraphs():
                        if paragraph.get_uuid() == paragraph_uuid:
                            print(f"DataManager: 找到匹配的段落 - UUID: {paragraph_uuid}")
                            # 添加注解
                            paragraph.add_annotation(sentence_uuid, annotation_text)
                            print(f"DataManager: 成功添加注解")
                            print(f"DataManager: 注解内容: {annotation_text}")
                            
                            # 重新填充BookModel的all_items列表，确保包含新添加的注解
                            book_model._populate_items()
                            # 发出布局变化信号，通知视图模型的布局已经改变
                            book_model.beginResetModel()
                            book_model.endResetModel()
                            
                            # 找到对应的模型索引并更新视图
                            global_row = book_model.find_global_row_by_uuid(sentence_uuid)
                            if global_row is not None:
                                # 转换为局部行号
                                local_row = book_model.global_to_local_row(global_row)
                                # 注解行是下一行
                                annotation_local_row = local_row + 1
                                annotation_index = book_model.index(annotation_local_row, 0)
                                if annotation_index.isValid():
                                    # 强制显示注解，确保它不会被隐藏
                                    annotation = book_model.get_annotation(annotation_index)
                                    if annotation:
                                        # 从隐藏集合中移除
                                        if annotation.get_uuid() in book_model.hidden_annotations:
                                            book_model.hidden_annotations.remove(annotation.get_uuid())
                                        # 添加强制显示标记
                                        book_model.force_show_annotations.add(annotation.get_uuid())
                                    # 显示注解
                                    book_model.show_annotation(annotation_index)
                                    # 发出数据变化信号
                                    book_model.dataChanged.emit(annotation_index, annotation_index)
                                    
                                    # 找到对应的视图并重新计算行高
                                    # 尝试直接使用book_model的视图
                                    try:
                                        # 找到对应的QTableView
                                        from PyQt5.QtWidgets import QApplication
                                        for widget in QApplication.topLevelWidgets():
                                            if hasattr(widget, 'text_view') and widget.text_view:
                                                text_view = widget.text_view
                                                if hasattr(text_view, 'book_view') and text_view.book_view.model == book_model:
                                                    # 重新计算注解行的行高
                                                    text_view.book_view.resizeRowToContents(annotation_local_row)
                                                    # 刷新视图
                                                    text_view.book_view.viewport().update()
                                                    break
                                    except Exception as e:
                                        print(f"查找视图失败: {e}")
                                    
                                    # 标记文件为脏
                                    self.mark_file_dirty(file_path)
                                    return True
            
            return False
        except Exception as e:
            debug_log(f"添加注解失败: {e}")
            import traceback
            traceback.print_exc()
            return False
