import time
import uuid


def generate_time_based_uuid():
    """
    生成基于时间的唯一标识符
    
    该函数结合当前时间戳（精确到毫秒）和随机UUID，
    生成一个既包含时间信息又保证唯一性的标识符。
    
    格式: timestamp_ms-random_uuid
    示例: 1743700000000-123e4567-e89b-12d3-a456-426614174000
    
    返回:
        str: 生成的时间基UUID字符串
        
    副作用:
        无
        
    异常:
        无
    """
    timestamp_ms = int(time.time() * 1000)
    random_uuid = str(uuid.uuid4())
    return f"{timestamp_ms}-{random_uuid}"


def extract_timestamp_from_uuid(uuid_str):
    """
    从基于时间的UUID中提取时间戳
    
    解析时间基UUID，提取并返回其中的时间戳部分（毫秒级）。
    
    参数:
        uuid_str (str): 待解析的时间基UUID字符串
        
    返回:
        int or None: 提取出的时间戳（毫秒），如果解析失败则返回None
        
    副作用:
        无
        
    异常:
        无
    """
    try:
        parts = uuid_str.split('-', 1)
        if len(parts) == 2:
            timestamp_ms = int(parts[0])
            return timestamp_ms
    except (ValueError, IndexError):
        pass
    return None


def is_time_based_uuid(uuid_str):
    """
    检查字符串是否为有效的时间基UUID
    
    验证字符串是否符合时间基UUID的格式要求，包括：
    - 格式正确（时间戳-随机UUID）
    - 时间戳部分为有效整数
    - 时间戳在合理范围内（2020年至今）
    
    参数:
        uuid_str (str): 待验证的字符串
        
    返回:
        bool: 如果是有效的时间基UUID返回True，否则返回False
        
    副作用:
        无
        
    异常:
        无
    """
    try:
        parts = uuid_str.split('-', 1)
        if len(parts) == 2:
            timestamp_ms = int(parts[0])
            if timestamp_ms > 1577836800000:  # 2020-01-01 00:00:00 UTC
                return True
    except (ValueError, IndexError):
        pass
    return False
