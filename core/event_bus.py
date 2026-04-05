from PyQt5.QtCore import QObject, pyqtSignal, QVariant
from typing import Dict, List, Callable, Any


class EventBus(QObject):
    """
    事件总线类，实现发布-订阅模式
    
    用于模块间的通信，确保模块间松耦合
    """
    
    # 信号定义
    _event_emitted = pyqtSignal(str, object)
    
    def __init__(self):
        super().__init__()
        self._subscribers: Dict[str, List[Callable]] = {}
        self._event_emitted.connect(self._notify_subscribers)
    
    def subscribe(self, event_name: str, callback: Callable[[Any], None]):
        """
        订阅事件
        
        参数:
            event_name (str): 事件名称
            callback (Callable): 回调函数
        """
        if event_name not in self._subscribers:
            self._subscribers[event_name] = []
        self._subscribers[event_name].append(callback)
    
    def unsubscribe(self, event_name: str, callback: Callable[[Any], None]):
        """
        取消订阅
        
        参数:
            event_name (str): 事件名称
            callback (Callable): 回调函数
        """
        if event_name in self._subscribers:
            try:
                self._subscribers[event_name].remove(callback)
            except ValueError:
                pass
    
    def publish(self, event_name: str, data: Any = None):
        """
        发布事件
        
        参数:
            event_name (str): 事件名称
            data (Any): 事件数据
        """
        self._event_emitted.emit(event_name, data)
    
    def _notify_subscribers(self, event_name: str, data: Any):
        """
        通知所有订阅者
        
        参数:
            event_name (str): 事件名称
            data (Any): 事件数据
        """
        if event_name in self._subscribers:
            for callback in self._subscribers[event_name]:
                try:
                    callback(data)
                except Exception as e:
                    print(f"事件处理失败: {e}")


# 全局事件总线实例
event_bus = EventBus()
