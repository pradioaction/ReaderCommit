from .uuid_utils import generate_time_based_uuid


class SentenceItem:
    """
    句子项目类，用于表示文档中的单个句子
    
    该类是QSDReader数据模型中的最小单位，负责存储句子文本、
    唯一标识符以及高亮信息。支持JSON序列化和反序列化操作。
    
    核心特性:
        - 每个句子拥有唯一的时间基UUID
        - 支持文本内容的获取和修改
        - 支持高亮区域的添加和管理
        - 完整的JSON序列化/反序列化能力
    """
    
    def __init__(self, text='', uuid=None):
        """
        初始化SentenceItem实例
        
        参数:
            text (str, optional): 句子的文本内容，默认为空字符串
            uuid (str, optional): 预定义的UUID，如果不提供则自动生成
            
        副作用:
            初始化UUID、文本内容和高亮列表
            
        异常:
            无
        """
        if uuid is not None:
            self.uuid = uuid
        else:
            self.uuid = generate_time_based_uuid()
        self.text = text
        self.highlights = []  # 存储高亮信息 [(start_pos, end_pos, text), ...]
    
    def add_highlight(self, start_pos, end_pos):
        """
        添加高亮区域
        
        在句子的指定位置范围内添加高亮标记，记录起始位置、结束位置
        和被高亮的文本内容。位置索引从0开始。
        
        参数:
            start_pos (int): 高亮起始位置（包含）
            end_pos (int): 高亮结束位置（不包含）
            
        返回:
            bool: 添加成功返回True，失败返回False
            
        副作用:
            将高亮信息添加到highlights列表，并打印调试信息
            
        异常:
            无
        """
        if 0 <= start_pos < end_pos <= len(self.text):
            selected_text = self.text[start_pos:end_pos]
            self.highlights.append((start_pos, end_pos, selected_text))
            print(f"高亮记录: 位置 {start_pos}-{end_pos}, 内容: '{selected_text}'")
            return True
        return False
    
    def get_highlights(self):
        """
        获取所有高亮信息
        
        返回该句子所有已添加的高亮区域列表。
        
        参数:
            无
            
        返回:
            list: 高亮信息列表，每个元素为元组(start_pos, end_pos, text)
            
        副作用:
            无
            
        异常:
            无
        """
        return self.highlights
    
    def get_uuid(self):
        """
        获取句子的唯一标识符
        
        参数:
            无
            
        返回:
            str: 该句子的时间基UUID字符串
            
        副作用:
            无
            
        异常:
            无
        """
        return self.uuid
    
    def set_text(self, text):
        """
        设置句子的文本内容
        
        更新句子的文本内容，同时会清除所有已有的高亮信息，
        因为文本改变后原有的高亮位置可能不再有效。
        
        参数:
            text (str): 新的句子文本内容
            
        返回:
            无
            
        副作用:
            更新text属性，清空highlights列表
            
        异常:
            无
        """
        self.text = text
        self.highlights = []
    
    def get_text(self):
        """
        获取句子的文本内容
        
        参数:
            无
            
        返回:
            str: 该句子的文本内容
            
        副作用:
            无
            
        异常:
            无
        """
        return self.text
    
    def to_json(self):
        """
        将句子对象序列化为JSON可序列化的字典
        
        用于数据持久化存储，将句子的UUID、文本内容和高亮信息
        转换为标准的Python字典格式。
        
        参数:
            无
            
        返回:
            dict: 包含句子完整信息的字典，键为'uuid'、'text'和'highlights'
            
        副作用:
            无
            
        异常:
            无
        """
        return {
            'uuid': self.uuid,
            'text': self.text,
            'highlights': self.highlights
        }
    
    @classmethod
    def from_json(cls, data):
        """
        从JSON字典数据创建SentenceItem实例
        
        类方法，用于从已序列化的JSON字典数据中恢复SentenceItem对象，
        包括UUID、文本内容和高亮信息。
        
        参数:
            data (dict): 包含句子信息的字典，需包含'uuid'、'text'和可选的'highlights'
            
        返回:
            SentenceItem: 重建的SentenceItem实例
            
        副作用:
            无
            
        异常:
            无
        """
        uuid = data.get('uuid')
        text = data.get('text', '')
        sentence = cls(text, uuid)
        sentence.highlights = data.get('highlights', [])
        return sentence
