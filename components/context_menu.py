from PyQt5.QtWidgets import QMenu
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QClipboard
from PyQt5.QtWidgets import QApplication

class ContextMenu(QMenu):
    def __init__(self, parent=None, is_edit_mode=False):
        super().__init__(parent)
        self.is_edit_mode = is_edit_mode
        self.init_menu()
    
    def init_menu(self):
        """初始化菜单"""
        if self.is_edit_mode:
            self.send_action = self.addAction("添加书签")
        else:
            self.send_action = self.addAction("添加书签")
        self.copy_action = self.addAction("复制")
    
    def exec_menu(self, pos, callback):
        """执行菜单并处理动作"""
        action = self.exec_(pos)
        if action == self.send_action:
            callback('send')
        elif action == self.copy_action:
            callback('copy')

class EditorMenu(ContextMenu):
    def __init__(self, parent=None):
        super().__init__(parent, is_edit_mode=True)
    
    def exec_menu(self, pos, editor, index, model, data_manager=None):
        """执行菜单并处理编辑器相关动作"""
        action = self.exec_(pos)
        if action == self.send_action:
            # 获取选中的文本
            selected_text = editor.textCursor().selectedText()
            # 获取文本在整个文本中的位置
            text = editor.toPlainText()
            cursor = editor.textCursor()
            selection_start = cursor.selectionStart()
            selection_end = cursor.selectionEnd()
            # 获取单元格坐标（需要从view中获取）
            # 这里简化处理，使用默认坐标
            from PyQt5.QtCore import QRect
            rect = QRect(0, 0, 100, 30)
            # 添加书签
            bookmark_info = model.add_bookmark(selected_text, rect, index, selection_start, selection_end)
            # 如果有DataManager，添加书签
            if data_manager and bookmark_info:
                data_manager.add_bookmark(bookmark_info)
            # 发出信号通知添加书签（如果model有这个信号）
            elif hasattr(model, 'bookmark_added') and bookmark_info:
                model.bookmark_added.emit(bookmark_info)
        elif action == self.copy_action:
            clipboard = QApplication.clipboard()
            clipboard.setText(editor.textCursor().selectedText())