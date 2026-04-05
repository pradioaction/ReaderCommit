from .uuid_utils import generate_time_based_uuid
from .paragraph_item import ParagraphItem


class BookItem:
    """
    书籍项目类，用于表示整个文档
    
    该类是QSDReader数据模型中的顶层单位，负责管理一组段落项目。
    每个书籍拥有唯一的时间基UUID，代表一个完整的文档。支持完整的
    段落管理操作和JSON序列化/反序列化能力。
    
    核心特性:
        - 每个书籍拥有唯一的时间基UUID
        - 管理段落列表
        - 支持完整的段落增删改查操作
        - 完整的JSON序列化/反序列化能力
        - 提供测试数据创建方法
    """
    
    def __init__(self, uuid=None):
        """
        初始化BookItem实例
        
        参数:
            uuid (str, optional): 预定义的UUID，如果不提供则自动生成
            
        副作用:
            初始化UUID和段落列表
            
        异常:
            无
        """
        if uuid is not None:
            self.uuid = uuid
        else:
            self.uuid = generate_time_based_uuid()
        self.paragraph_items = []  # 存储ParagraphItem的列表
    
    def add_paragraph(self):
        """
        向书籍中添加新段落
        
        创建一个新的ParagraphItem并添加到书籍的段落列表中。
        
        参数:
            无
            
        返回:
            ParagraphItem: 新创建的段落对象
            
        副作用:
            在paragraph_items列表中添加新段落
            
        异常:
            无
        """
        paragraph_item = ParagraphItem()
        self.paragraph_items.append(paragraph_item)
        return paragraph_item
    
    def get_paragraphs(self):
        """
        获取书籍中的所有段落
        
        参数:
            无
            
        返回:
            list: 包含所有ParagraphItem对象的列表
            
        副作用:
            无
            
        异常:
            无
        """
        return self.paragraph_items
    
    def get_paragraph_by_uuid(self, paragraph_uuid):
        """
        根据UUID查找段落
        
        在书籍的段落列表中查找并返回指定UUID的段落对象。
        
        参数:
            paragraph_uuid (str): 目标段落的UUID
            
        返回:
            ParagraphItem or None: 找到返回段落对象，未找到返回None
            
        副作用:
            无
            
        异常:
            无
        """
        for paragraph in self.paragraph_items:
            if paragraph.get_uuid() == paragraph_uuid:
                return paragraph
        return None
    
    def remove_paragraph(self, paragraph_uuid):
        """
        根据UUID删除段落
        
        从书籍中移除指定UUID的段落。
        
        参数:
            paragraph_uuid (str): 要删除的段落UUID
            
        返回:
            bool: 删除成功返回True，失败返回False
            
        副作用:
            从paragraph_items中移除段落
            
        异常:
            无
        """
        for i, paragraph in enumerate(self.paragraph_items):
            if paragraph.get_uuid() == paragraph_uuid:
                self.paragraph_items.pop(i)
                return True
        return False
    
    def get_uuid(self):
        """
        获取书籍的唯一标识符
        
        参数:
            无
            
        返回:
            str: 该书籍的时间基UUID字符串
            
        副作用:
            无
            
        异常:
            无
        """
        return self.uuid
    
    def to_json(self):
        """
        将书籍对象序列化为JSON可序列化的字典
        
        用于数据持久化存储，将书籍的UUID和所有段落
        转换为标准的Python字典格式。
        
        参数:
            无
            
        返回:
            dict: 包含书籍完整信息的字典，键为'uuid'和'paragraphs'
            
        副作用:
            无
            
        异常:
            无
        """
        return {
            'uuid': self.uuid,
            'paragraphs': [paragraph.to_json() for paragraph in self.paragraph_items]
        }
    
    @classmethod
    def from_json(cls, data):
        """
        从JSON字典数据创建BookItem实例
        
        类方法，用于从已序列化的JSON字典数据中恢复BookItem对象，
        包括UUID和所有段落。
        
        参数:
            data (dict): 包含书籍信息的字典，需包含'uuid'和可选的'paragraphs'
            
        返回:
            BookItem: 重建的BookItem实例
            
        副作用:
            无
            
        异常:
            无
        """
        uuid = data.get('uuid')
        book = cls(uuid)
        
        paragraphs_data = data.get('paragraphs', [])
        for paragraph_data in paragraphs_data:
            paragraph = ParagraphItem.from_json(paragraph_data)
            book.paragraph_items.append(paragraph)
        
        return book
    
    @classmethod
    def create_test_book(cls):
        """
        创建带有示例数据的测试书籍
        
        类方法，用于快速创建一个包含示例段落、句子和注解的测试书籍，
        主要用于开发和测试目的。
        
        参数:
            无
            
        返回:
            BookItem: 包含示例数据的BookItem实例
            
        副作用:
            无
            
        异常:
            无
        """
        book = cls()
        
        paragraph1 = book.add_paragraph()
        paragraph1.add_sentence("这是第一个句子，用于测试文本显示功能。", "这是第一个句子的注解")
        paragraph1.add_sentence("这是第二个句子，用于测试高亮功能。")
        
        paragraph2 = book.add_paragraph()   
        paragraph3 = book.add_paragraph()
        paragraph3.add_sentence("这是第三段的第一句。", "第三段第一句的注解")
        paragraph3.add_sentence("这是第三段的第二句。")
        paragraph3.add_sentence("这是第三段的第三句。", "第三段第三句的注解")

        paragraph4 = book.add_paragraph()
        paragraph4.add_sentence("这是第四段的第一句。我们设置了一段长文本用于测试换行功能。比如说天苍苍，地黄黄，人人人，月月月，年年年。", "第四段第一句的注解")
        paragraph4.add_sentence("这是第四段的第二句。")
        paragraph4.add_sentence("这是第四段的第三句。", "第四段第三句的注解，测试一下换行功能。比如说天苍苍，地黄黄，人人人，月月月，年年年。还有")

        paragraph5 = book.add_paragraph()
        paragraph5.add_sentence("这是第五段的第一句。", "第五段第一句的注解")
        paragraph5.add_sentence("这是第五段的第二句。")
        paragraph5.add_sentence("这是第五段的第三句。", "第五段第三句的注解")

        paragraph6 = book.add_paragraph()
        paragraph6.add_sentence("这是第六段的第一句。", "第六段第一句的注解")
        paragraph6.add_sentence("这是第六段的第二句。")
        paragraph6.add_sentence("这是第六段的第三句。", "第六段第三句的注解")

        return book
    
    def add_annotation_by_uuid(self, paragraph_uuid, sentence_uuid, annotation_text):
        """
        标准化的注解接收方法
        
        根据UUID找到对应的段落和句子，添加或更新注解
        
        参数:
            paragraph_uuid (str): 段落UUID
            sentence_uuid (str): 句子UUID
            annotation_text (str): 注解文本
            
        返回:
            bool: 添加成功返回True，失败返回False
        """
        try:
            # 查找段落
            paragraph = self.get_paragraph_by_uuid(paragraph_uuid)
            if not paragraph:
                return False
            
            # 查找句子
            sentence = paragraph.get_sentence_by_uuid(sentence_uuid)
            if not sentence:
                return False
            
            # 添加或更新注解
            existing_annotation = paragraph.get_annotation(sentence_uuid)
            if existing_annotation:
                # 更新现有注解
                paragraph.update_annotation(sentence_uuid, annotation_text)
            else:
                # 添加新注解
                paragraph.add_annotation(sentence_uuid, annotation_text)
            
            return True
        except Exception as e:
            print(f"添加注解失败: {e}")
            return False
