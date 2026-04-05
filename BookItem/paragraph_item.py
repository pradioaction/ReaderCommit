from .uuid_utils import generate_time_based_uuid
from .sentence_item import SentenceItem


class ParagraphItem:
    """
    段落项目类，用于表示文档中的一个段落
    
    该类是QSDReader数据模型中的中间层次单位，负责管理一组句子项目
    及其对应的注解。每个段落拥有唯一的时间基UUID，支持完整的CRUD操作
    和JSON序列化/反序列化能力。
    
    核心特性:
        - 每个段落拥有唯一的时间基UUID
        - 管理句子列表和对应的注解映射
        - 句子和注解通过共享UUID进行关联
        - 支持完整的句子和注解增删改查操作
        - 完整的JSON序列化/反序列化能力
    """
    
    def __init__(self, uuid=None):
        """
        初始化ParagraphItem实例
        
        参数:
            uuid (str, optional): 预定义的UUID，如果不提供则自动生成
            
        副作用:
            初始化UUID、句子列表和注解字典
            
        异常:
            无
        """
        if uuid is not None:
            self.uuid = uuid
        else:
            self.uuid = generate_time_based_uuid()
        self.sentence_items = []  # 存储SentenceItem的列表
        self.annotation_items = {}  # 存储注解，键为句子UUID，值为注解SentenceItem
    
    def add_sentence(self, text='', annotation_text=''):
        """
        向段落中添加新句子
        
        创建一个新的SentenceItem并添加到段落的句子列表中，
        同时可选择性地为该句子添加注解内容。
        
        参数:
            text (str, optional): 句子的文本内容，默认为空字符串
            annotation_text (str, optional): 句子对应的注解文本，默认为空
            
        返回:
            SentenceItem: 新创建的句子对象
            
        副作用:
            在sentence_items列表中添加新句子，可能在annotation_items中添加新注解
            
        异常:
            无
        """
        sentence_item = SentenceItem(text)
        self.sentence_items.append(sentence_item)
        
        if annotation_text:
            self.add_annotation(sentence_item.get_uuid(), annotation_text)
        
        return sentence_item
    
    def add_annotation(self, sentence_uuid, annotation_text):
        """
        为指定句子添加注解
        
        检查句子是否存在，然后为其创建一个注解对象，注解与句子共享UUID。
        
        参数:
            sentence_uuid (str): 要添加注解的句子UUID
            annotation_text (str): 注解的文本内容
            
        返回:
            SentenceItem or bool: 成功返回创建的注解对象，失败返回False
            
        副作用:
            在annotation_items字典中添加新注解项
            
        异常:
            无
        """
        sentence = self.get_sentence_by_uuid(sentence_uuid)
        if not sentence:
            return False
        
        annotation_item = SentenceItem(annotation_text)
        annotation_item.uuid = sentence_uuid  # 共享同一个UUID
        self.annotation_items[sentence_uuid] = annotation_item
        return annotation_item
    
    def get_annotation(self, sentence_uuid):
        """
        获取指定句子的注解
        
        参数:
            sentence_uuid (str): 目标句子的UUID
            
        返回:
            SentenceItem or None: 存在则返回注解对象，否则返回None
            
        副作用:
            无
            
        异常:
            无
        """
        return self.annotation_items.get(sentence_uuid)
    
    def update_annotation(self, sentence_uuid, new_text):
        """
        更新指定句子的注解文本
        
        参数:
            sentence_uuid (str): 目标句子的UUID
            new_text (str): 新的注解文本内容
            
        返回:
            bool: 更新成功返回True，失败返回False
            
        副作用:
            修改注解对象的文本内容
            
        异常:
            无
        """
        if sentence_uuid in self.annotation_items:
            self.annotation_items[sentence_uuid].set_text(new_text)
            return True
        return False
    
    def remove_annotation(self, sentence_uuid):
        """
        删除指定句子的注解
        
        参数:
            sentence_uuid (str): 目标句子的UUID
            
        返回:
            bool: 删除成功返回True，失败返回False
            
        副作用:
            从annotation_items字典中移除对应的注解项
            
        异常:
            无
        """
        if sentence_uuid in self.annotation_items:
            del self.annotation_items[sentence_uuid]
            return True
        return False
    
    def get_sentences(self):
        """
        获取段落中的所有句子
        
        参数:
            无
            
        返回:
            list: 包含所有SentenceItem对象的列表
            
        副作用:
            无
            
        异常:
            无
        """
        return self.sentence_items
    
    def get_sentence_by_uuid(self, sentence_uuid):
        """
        根据UUID查找句子
        
        在段落的句子列表中查找并返回指定UUID的句子对象。
        
        参数:
            sentence_uuid (str): 目标句子的UUID
            
        返回:
            SentenceItem or None: 找到返回句子对象，未找到返回None
            
        副作用:
            无
            
        异常:
            无
        """
        for sentence in self.sentence_items:
            if sentence.get_uuid() == sentence_uuid:
                return sentence
        return None
    
    def remove_sentence(self, sentence_uuid):
        """
        根据UUID删除句子及其对应的注解
        
        从段落中移除指定UUID的句子，同时删除该句子对应的注解（如果存在）。
        
        参数:
            sentence_uuid (str): 要删除的句子UUID
            
        返回:
            bool: 删除成功返回True，失败返回False
            
        副作用:
            从sentence_items中移除句子，从annotation_items中移除对应注解
            
        异常:
            无
        """
        for i, sentence in enumerate(self.sentence_items):
            if sentence.get_uuid() == sentence_uuid:
                self.sentence_items.pop(i)
                if sentence_uuid in self.annotation_items:
                    del self.annotation_items[sentence_uuid]
                return True
        return False
    
    def update_sentence(self, sentence_uuid, new_text):
        """
        根据UUID更新句子文本内容
        
        参数:
            sentence_uuid (str): 要更新的句子UUID
            new_text (str): 新的句子文本内容
            
        返回:
            bool: 更新成功返回True，失败返回False
            
        副作用:
            修改句子对象的文本内容
            
        异常:
            无
        """
        for sentence in self.sentence_items:
            if sentence.get_uuid() == sentence_uuid:
                sentence.set_text(new_text)
                return True
        return False
    
    def get_uuid(self):
        """
        获取段落的唯一标识符
        
        参数:
            无
            
        返回:
            str: 该段落的时间基UUID字符串
            
        副作用:
            无
            
        异常:
            无
        """
        return self.uuid
    
    def to_json(self):
        """
        将段落对象序列化为JSON可序列化的字典
        
        用于数据持久化存储，将段落的UUID、所有句子和所有注解
        转换为标准的Python字典格式。
        
        参数:
            无
            
        返回:
            dict: 包含段落完整信息的字典，键为'uuid'、'sentences'和'annotations'
            
        副作用:
            无
            
        异常:
            无
        """
        return {
            'uuid': self.uuid,
            'sentences': [sentence.to_json() for sentence in self.sentence_items],
            'annotations': {sentence_uuid: annotation.to_json() 
                          for sentence_uuid, annotation in self.annotation_items.items()}
        }
    
    @classmethod
    def from_json(cls, data):
        """
        从JSON字典数据创建ParagraphItem实例
        
        类方法，用于从已序列化的JSON字典数据中恢复ParagraphItem对象，
        包括UUID、所有句子和所有注解。句子和注解会正确关联。
        
        参数:
            data (dict): 包含段落信息的字典，需包含'uuid'、'sentences'和可选的'annotations'
            
        返回:
            ParagraphItem: 重建的ParagraphItem实例
            
        副作用:
            无
            
        异常:
            无
        """
        uuid = data.get('uuid')
        paragraph = cls(uuid)
        
        sentences_data = data.get('sentences', [])
        for sentence_data in sentences_data:
            sentence = SentenceItem.from_json(sentence_data)
            paragraph.sentence_items.append(sentence)
        
        annotations_data = data.get('annotations', {})
        for sentence_uuid, annotation_data in annotations_data.items():
            annotation = SentenceItem.from_json(annotation_data)
            annotation.uuid = sentence_uuid  # 确保共享同一个UUID
            paragraph.annotation_items[sentence_uuid] = annotation
        
        return paragraph
