import uuid
import sys
from PyQt5.QtCore import QAbstractTableModel, QModelIndex, Qt, pyqtSignal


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


class BookModel(QAbstractTableModel):
    """
    书籍数据模型类，继承自QAbstractTableModel
    
    该类是Qt的Model-View架构中的数据模型部分，负责将BookItem
    数据结构转换为Qt视图可以显示和编辑的表格数据。每个句子和其
    对应的注解各占一行，形成交替的句子-注解对显示结构。
    
    核心特性:
        - 继承自QAbstractTableModel，实现Qt表格模型接口
        - 句子和注解交替显示（句子行和注解行）
        - 支持数据的获取、设置和编辑
        - 支持注解的隐藏和显示
        - 提供句子-注解对的动态添加
        - 支持滑动窗口机制以优化大文件性能
    """
    
    SideRole = Qt.UserRole + 1
    
    # 滑动窗口配置
    WINDOW_SIZE = 1500  # 窗口大小 1500 行
    LOAD_BATCH = 500    # 每次加载 500 行
    TRIGGER_THRESHOLD = 50  # 触发加载的阈值 50 行
    
    window_changed = pyqtSignal(int, int)  # (window_start, window_end) 窗口位置变化信号
    data_edited = pyqtSignal()  # 数据编辑信号，用于标记文件为未保存状态
    
    def __init__(self, book, parent=None):
        """
        初始化BookModel实例
        
        参数:
            book (BookItem): 要显示和编辑的书籍对象
            parent (QObject, optional): 父对象，默认为None
            
        副作用:
            初始化模型UUID、书籍引用、项目列表和隐藏注解集合，
            并调用_populate_items()填充数据
            
        异常:
            无
        """
        super().__init__(parent)
        debug_log("BookModel初始化开始...")
        self.uuid = str(uuid.uuid4())
        self.book = book
        self.all_items = []  # 存储所有项目
        self.hidden_annotations = set()
        self.force_show_annotations = set()  # 强制显示的注释集合
        
        # 滑动窗口相关
        self.use_sliding_window = False
        self.total_cell_count = 0
        self.window_start = 0  # 窗口起始行（全局行号）
        self.window_end = 0    # 窗口结束行（全局行号）
        
        debug_log("开始填充items...")
        self._populate_items()
        debug_log(f"BookModel初始化完成，共 {len(self.all_items)} 个句子-注解对")
        
        # 检查是否需要启用滑动窗口
        self._check_sliding_window()
    
    def _check_sliding_window(self):
        """检查是否需要启用滑动窗口"""
        self.total_cell_count = len(self.all_items) * 2  # 每个item占2个单元格
        debug_log(f"总单元格数: {self.total_cell_count}")
        
        if self.total_cell_count > self.WINDOW_SIZE:
            self.use_sliding_window = True
            debug_log("启用滑动窗口模式")
            self._init_window(0)
        else:
            self.use_sliding_window = False
            debug_log("使用完整加载模式")
            self.window_start = 0
            self.window_end = self.total_cell_count
    
    def _init_window(self, target_row):
        """初始化窗口位置，使目标行位于可见区域"""
        if not self.use_sliding_window:
            return
        
        # 计算窗口起始位置，使目标行居中
        window_start = max(0, target_row - self.WINDOW_SIZE // 2)
        window_start = min(window_start, self.total_cell_count - self.WINDOW_SIZE)
        
        self.window_start = window_start
        self.window_end = min(window_start + self.WINDOW_SIZE, self.total_cell_count)
        
        debug_log(f"初始化窗口: 起始={self.window_start}, 结束={self.window_end}, 目标行={target_row}")
        
        self.modelReset.emit()
        self.window_changed.emit(self.window_start, self.window_end)
    
    def _slide_window_down(self):
        """向下滑动窗口"""
        if not self.use_sliding_window:
            return False
        
        new_start = self.window_start + self.LOAD_BATCH
        new_end = self.window_end + self.LOAD_BATCH
        
        if new_end > self.total_cell_count:
            new_end = self.total_cell_count
            new_start = max(0, new_end - self.WINDOW_SIZE)
        
        if new_start == self.window_start:
            return False
        
        debug_log(f"向下滑动窗口: 旧起始={self.window_start}, 旧结束={self.window_end} -> 新起始={new_start}, 新结束={new_end}")
        
        self.window_start = new_start
        self.window_end = new_end
        
        self.modelReset.emit()
        self.window_changed.emit(self.window_start, self.window_end)
        
        return True
    
    def _slide_window_up(self):
        """向上滑动窗口"""
        if not self.use_sliding_window:
            return False
        
        new_start = self.window_start - self.LOAD_BATCH
        new_end = self.window_end - self.LOAD_BATCH
        
        if new_start < 0:
            new_start = 0
            new_end = min(self.WINDOW_SIZE, self.total_cell_count)
        
        if new_start == self.window_start:
            return False
        
        debug_log(f"向上滑动窗口: 旧起始={self.window_start}, 旧结束={self.window_end} -> 新起始={new_start}, 新结束={new_end}")
        
        self.window_start = new_start
        self.window_end = new_end
        
        self.modelReset.emit()
        self.window_changed.emit(self.window_start, self.window_end)
        
        return True
    
    def jump_to_row(self, global_row):
        """跳转到指定的全局行"""
        if not self.use_sliding_window:
            return
        
        debug_log(f"跳转到全局行: {global_row}")
        
        # 检查是否已经在窗口内
        if self.window_start <= global_row < self.window_end:
            debug_log("目标行已在窗口内")
            return
        
        self._init_window(global_row)
    
    def check_and_slide_window(self, current_local_row):
        """检查并滑动窗口"""
        if not self.use_sliding_window:
            return False
        
        # 转换为全局行号
        current_global_row = current_local_row + self.window_start
        
        debug_log(f"检查滑动窗口: 当前局部行={current_local_row}, 全局行={current_global_row}, 窗口=[{self.window_start}, {self.window_end})")
        
        # 检查是否接近窗口顶部
        if current_global_row < self.window_start + self.TRIGGER_THRESHOLD:
            debug_log("接近窗口顶部，向上滑动")
            return self._slide_window_up()
        
        # 检查是否接近窗口底部
        if current_global_row > self.window_end - self.TRIGGER_THRESHOLD - 1:
            debug_log("接近窗口底部，向下滑动")
            return self._slide_window_down()
        
        return False
    
    def global_to_local_row(self, global_row):
        """将全局行号转换为局部行号"""
        if not self.use_sliding_window:
            return global_row
        return global_row - self.window_start
    
    def local_to_global_row(self, local_row):
        """将局部行号转换为全局行号"""
        if not self.use_sliding_window:
            return local_row
        return local_row + self.window_start
    
    def _populate_items(self):
        """
        从BookItem数据填充模型项目列表
        
        遍历书籍中的所有段落和句子，将每个句子及其对应的注解
        组织成(句子, 注解)元组，并存储在items列表中。如果句子
        没有注解，则创建一个空的注解对象。同时根据注解内容自动
        隐藏空注解。
        
        参数:
            无
            
        返回:
            无
            
        副作用:
            填充self.all_items列表
            
        异常:
            无
        """
        from .sentence_item import SentenceItem
        paragraphs = self.book.get_paragraphs()
        total_paragraphs = len(paragraphs)
        debug_log(f"开始填充items，共 {total_paragraphs} 个段落")
        
        # 清空现有数据
        self.all_items = []
        self.hidden_annotations = set()
        
        count = 0
        for idx, paragraph in enumerate(paragraphs):
            if idx % 100 == 0:
                debug_log(f"填充items进度: {idx + 1}/{total_paragraphs}")
            
            for sentence in paragraph.get_sentences():
                annotation = paragraph.get_annotation(sentence.get_uuid())
                if not annotation:
                    annotation = SentenceItem("")
                    annotation.uuid = sentence.get_uuid()
                    paragraph.add_annotation(sentence.get_uuid(), "")
                self.all_items.append((sentence, annotation))
                # 自动隐藏空注解
                if not annotation.get_text().strip():
                    self.hidden_annotations.add(annotation.get_uuid())
                count += 1
        
        debug_log(f"items填充完成，共 {count} 个句子-注解对")
    
    def rowCount(self, parent):
        """
        返回模型的行数（窗口内的行数）
        """
        if self.use_sliding_window:
            return self.window_end - self.window_start
        else:
            count = 0
            for sentence, annotation in self.all_items:
                count += 1
                count += 1
            return count
    
    def columnCount(self, parent):
        """
        返回模型的列数
        
        该表格模型始终只有一列，用于显示句子或注解文本。
        
        参数:
            parent (QModelIndex): 父索引，未使用
            
        返回:
            int: 固定返回1
            
        副作用:
            无
            
        异常:
            无
        """
        return 1
    
    def _get_item_for_row(self, global_row):
        """根据全局行号获取对应的item"""
        item_index = global_row // 2
        if item_index >= len(self.all_items):
            return None, None, False
        is_sentence_row = global_row % 2 == 0
        sentence, annotation = self.all_items[item_index]
        return sentence, annotation, is_sentence_row
    
    def data(self, index, role):
        """
        获取指定索引和角色的数据
        """
        if not index.isValid():
            return None
        
        local_row = index.row()
        global_row = self.local_to_global_row(local_row)
        
        sentence, annotation, is_sentence_row = self._get_item_for_row(global_row)
        
        if sentence is None:
            return None
        
        if is_sentence_row:
            if role == Qt.DisplayRole:
                return sentence.get_text()
            elif role == self.SideRole:
                return 0
        else:
            if role == Qt.DisplayRole:
                if annotation and annotation.get_uuid() in self.hidden_annotations:
                    return ""
                return annotation.get_text() if annotation else ""
            elif role == self.SideRole:
                return 1
        
        return None
    
    def setData(self, index, value, role=Qt.EditRole):
        """
        设置指定索引的数据
        """
        if not index.isValid():
            return False
        
        local_row = index.row()
        global_row = self.local_to_global_row(local_row)
        
        sentence, annotation, is_sentence_row = self._get_item_for_row(global_row)
        
        if sentence is None:
            return False
        
        if is_sentence_row:
            if role == Qt.EditRole:
                sentence.set_text(value)
                self.dataChanged.emit(index, index)
                self.data_edited.emit()
                return True
            return False
        else:
            if role == Qt.EditRole:
                if annotation:
                    annotation.set_text(value)
                else:
                    from .sentence_item import SentenceItem
                    annotation = SentenceItem(value)
                    annotation.uuid = sentence.get_uuid()
                    for paragraph in self.book.get_paragraphs():
                        if paragraph.get_sentence_by_uuid(sentence.get_uuid()):
                            paragraph.add_annotation(sentence.get_uuid(), value)
                            break
                    # 更新all_items中的引用
                    item_index = global_row // 2
                    self.all_items[item_index] = (sentence, annotation)
                # 根据内容自动更新隐藏状态（除非被强制显示）
                annotation_uuid = annotation.get_uuid()
                if annotation_uuid not in self.force_show_annotations:
                    if value.strip():
                        if annotation_uuid in self.hidden_annotations:
                            self.hidden_annotations.remove(annotation_uuid)
                    else:
                        self.hidden_annotations.add(annotation_uuid)
                self.dataChanged.emit(index, index)
                self.data_edited.emit()
                return True
            return False
    
    def flags(self, index):
        """
        返回指定索引项目的标志
        
        定义项目的可用操作标志，所有项目都是启用、可选择和可编辑的。
        
        参数:
            index (QModelIndex): 要获取标志的模型索引
            
        返回:
            Qt.ItemFlags: 项目标志组合
            
        副作用:
            无
            
        异常:
            无
        """
        if not index.isValid():
            return Qt.NoItemFlags
        
        return Qt.ItemIsEnabled | Qt.ItemIsSelectable | Qt.ItemIsEditable
    
    def addPair(self, sentence_text, annotation_text=""):
        """
        添加新的句子-注解对
        """
        from .sentence_item import SentenceItem
        from .paragraph_item import ParagraphItem
        
        sentence = SentenceItem(sentence_text)
        
        annotation = None
        if annotation_text:
            annotation = SentenceItem(annotation_text)
            annotation.uuid = sentence.get_uuid()
        
        # 添加到all_items
        self.all_items.append((sentence, annotation))
        
        # 更新总计数
        self.total_cell_count += 2
        
        # 如果启用了滑动窗口且窗口在末尾，扩展窗口
        if self.use_sliding_window:
            if self.window_end >= self.total_cell_count - 2:
                self.window_end = self.total_cell_count
                if self.window_end - self.window_start > self.WINDOW_SIZE:
                    self.window_start = self.window_end - self.WINDOW_SIZE
                self.modelReset.emit()
        
        if self.book.get_paragraphs():
            paragraph = self.book.get_paragraphs()[0]
            paragraph.add_sentence(sentence_text, annotation_text)
        else:
            paragraph = self.book.add_paragraph()
            paragraph.add_sentence(sentence_text, annotation_text)
    
    def get_sentence(self, index):
        """
        获取指定索引的句子对象
        """
        if not index.isValid():
            return None
        
        local_row = index.row()
        global_row = self.local_to_global_row(local_row)
        
        item_index = global_row // 2
        
        if item_index >= len(self.all_items):
            return None
        
        return self.all_items[item_index][0]
    
    def get_annotation(self, index):
        """
        获取指定索引句子的注解对象
        """
        if not index.isValid():
            return None
        
        local_row = index.row()
        global_row = self.local_to_global_row(local_row)
        
        item_index = global_row // 2
        
        if item_index >= len(self.all_items):
            return None
        
        return self.all_items[item_index][1]
    
    @classmethod
    def from_book_item(cls, book_item, parent=None):
        """
        从BookItem创建BookModel实例
        
        类方法，从BookItem对象创建并返回BookModel实例。
        
        参数:
            book_item (BookItem): 要包装的书籍对象
            parent (QObject, optional): 父对象，默认为None
            
        返回:
            BookModel: 新创建的BookModel实例
            
        副作用:
            无
            
        异常:
            无
        """
        return cls(book_item, parent)
    
    def get_uuid(self):
        """
        获取模型的唯一标识符
        
        参数:
            无
            
        返回:
            str: 该模型的UUID字符串
            
        副作用:
            无
            
        异常:
            无
        """
        return self.uuid
    
    def add_bookmark(self, text, rect, index, selection_start=0, selection_end=0):
        """
        添加书签
        
        返回添加书签所需的信息，包括句子UUID、段落UUID、选中的文本内容和文本范围。
        注意：保存的是全局行号！
        """
        print(f"\n=== 添加书签 ===")
        print(f"文本内容: {text}")
        print(f"坐标位置: x={rect.x()}, y={rect.y()}, width={rect.width()}, height={rect.height()}")
        print(f"选择范围: 开始={selection_start}, 结束={selection_end}")
        
        local_row = index.row()
        global_row = self.local_to_global_row(local_row)
        print(f"Model Index: 局部行={local_row}, 全局行={global_row}, 列={index.column()}")
        
        # 获取句子和段落UUID
        sentence = self.get_sentence(index)
        sentence_uuid = sentence.get_uuid() if sentence else None
        
        paragraph_uuid = None
        if sentence_uuid:
            for paragraph in self.book.get_paragraphs():
                if paragraph.get_sentence_by_uuid(sentence_uuid):
                    paragraph_uuid = paragraph.get_uuid()
                    break
        
        print(f"句子UUID: {sentence_uuid}")
        print(f"段落UUID: {paragraph_uuid}")
        print(f"====================\n")
        
        return {
            'sentence_uuid': sentence_uuid,
            'paragraph_uuid': paragraph_uuid,
            'text': text,
            'selection_start': selection_start,
            'selection_end': selection_end,
            'index_row': global_row,  # 保存全局行号
            'index_column': index.column()
        }
    
    def hide_annotation(self, index):
        """
        隐藏指定索引的注解
        
        将指定索引位置的注解标记为隐藏状态，使其在视图中不显示。
        
        参数:
            index (QModelIndex): 要隐藏注解的模型索引（可以是句子行或注解行）
            
        返回:
            无
            
        副作用:
            将注解UUID添加到hidden_annotations集合，
            并发出dataChanged信号
            
        异常:
            无
        """
        annotation = self.get_annotation(index)
        if annotation:
            self.hidden_annotations.add(annotation.get_uuid())
            # 移除强制显示标记
            if annotation.get_uuid() in self.force_show_annotations:
                self.force_show_annotations.remove(annotation.get_uuid())
            # 找到注解行的索引
            local_row = index.row()
            global_row = self.local_to_global_row(local_row)
            # 如果是句子行，注解行是下一行
            if global_row % 2 == 0:
                annotation_global_row = global_row + 1
                annotation_local_row = self.global_to_local_row(annotation_global_row)
                annotation_index = self.index(annotation_local_row, 0)
                if annotation_index.isValid():
                    self.dataChanged.emit(annotation_index, annotation_index)
            else:
                self.dataChanged.emit(index, index)
    
    def show_annotation(self, index):
        """
        显示指定索引的注解
        
        将指定索引位置的注解标记为显示状态，使其在视图中可见。
        无论注解内容如何，都强制显示。
        
        参数:
            index (QModelIndex): 要显示注解的模型索引（可以是句子行或注解行）
            
        返回:
            无
            
        副作用:
            从hidden_annotations集合中移除注解UUID，
            添加强制显示标记，并发出dataChanged信号
            
        异常:
            无
        """
        annotation = self.get_annotation(index)
        if annotation:
            # 添加强制显示标记
            self.force_show_annotations.add(annotation.get_uuid())
            # 从隐藏集合中移除
            if annotation.get_uuid() in self.hidden_annotations:
                self.hidden_annotations.remove(annotation.get_uuid())
            # 找到注解行的索引
            local_row = index.row()
            global_row = self.local_to_global_row(local_row)
            # 如果是句子行，注解行是下一行
            if global_row % 2 == 0:
                annotation_global_row = global_row + 1
                annotation_local_row = self.global_to_local_row(annotation_global_row)
                annotation_index = self.index(annotation_local_row, 0)
                if annotation_index.isValid():
                    self.dataChanged.emit(annotation_index, annotation_index)
            else:
                self.dataChanged.emit(index, index)
    
    def is_annotation_hidden(self, index):
        """
        检查指定索引的注解是否被隐藏
        
        参数:
            index (QModelIndex): 要检查的模型索引
            
        返回:
            bool: 如果注解被隐藏返回True，否则返回False
        """
        annotation = self.get_annotation(index)
        if annotation:
            return annotation.get_uuid() in self.hidden_annotations
        return False
    
    def find_global_row_by_uuid(self, sentence_uuid):
        """
        通过句子UUID查找对应的全局行号
        
        遍历all_items，查找匹配的UUID，若找到返回对应的全局行号，否则返回None。
        优化搜索策略，只查阅对应uuid周边的项，避免遍历所有项。
        理由：
        1. 即使是语句变化，也就是相对位置变化，向上向下等，
           也可以通过遍历周边项找到对应的全局行号。

        参数:
            sentence_uuid (str): 要查找的句子UUID
            
        返回:
            int或None: 找到的全局行号，未找到则返回None
        """
        for item_index, (sentence, annotation) in enumerate(self.all_items):
            if sentence.get_uuid() == sentence_uuid:
                return item_index * 2
        return None
    def find_global_row_by_uuid_index(self, sentence_uuid, index):
        """
        通过句子UUID查找对应的全局行号
        
        使用三层渐进式搜索窗口策略，从原始位置附近开始搜索，逐步扩大搜索范围。
        理由：
        1. 即使是语句变化，也就是相对位置变化，向上向下等，
           也可以通过遍历周边项找到对应的全局行号。

        参数:
            sentence_uuid (str): 要查找的句子UUID
            index (QModelIndex): 原始位置的模型索引
            
        返回:
            int或None: 找到的全局行号，未找到则返回None
        """
        if not index.isValid():
            return None
        
        local_row = index.row()
        global_row = self.local_to_global_row(local_row)
        item_index = global_row // 2
        
        total_items = len(self.all_items)
        if total_items == 0:
            return None
        
        search_windows = [20, 50, 100]
        
        for window_size in search_windows:
            start = max(0, item_index - window_size)
            end = min(total_items - 1, item_index + window_size)
            
            for i in range(start, end + 1):
                sentence, annotation = self.all_items[i]
                if sentence.get_uuid() == sentence_uuid:
                    return i * 2
        
        return None
    
    def get_sentence_uuids(self, sentence_index):
        """
        获取指定句子索引的UUID信息
        
        参数:
            sentence_index (int): 句子索引
            
        返回:
            dict: 包含book_uuid、paragraph_uuid、sentence_uuid的字典
        """
        try:
            if sentence_index < 0 or sentence_index >= len(self.all_items):
                return None
            
            # 获取句子对象
            sentence, _ = self.all_items[sentence_index]
            sentence_uuid = sentence.get_uuid()
            
            # 获取段落UUID
            paragraph_uuid = None
            for paragraph in self.book.get_paragraphs():
                if paragraph.get_sentence_by_uuid(sentence_uuid):
                    paragraph_uuid = paragraph.get_uuid()
                    break
            
            # 获取书籍UUID
            book_uuid = self.book.get_uuid()
            
            return {
                'book_uuid': book_uuid,
                'paragraph_uuid': paragraph_uuid,
                'sentence_uuid': sentence_uuid
            }
        except Exception as e:
            debug_log(f"获取UUID信息失败: {e}")
            return None