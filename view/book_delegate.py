import sys
from PyQt5.QtWidgets import QStyledItemDelegate, QStyle, QTextEdit
from PyQt5.QtCore import QSize, Qt, QRect, QEvent
from PyQt5.QtGui import QPainter, QPen, QColor, QBrush, QKeyEvent, QFont
from settingmanager import SettingsManager
from core.event_bus import event_bus
from PyQt5.QtGui import QFontMetrics

class ResizingTextEdit(QTextEdit):
    """自定义文本编辑器，支持检测换行并自动调整行高"""
    
    def __init__(self, parent, index, view):
        super().__init__(parent)
        self._index = index
        self._view = view
        # 设置字体大小
        from settingmanager import SettingsManager
        settings_manager = SettingsManager()
        try:
            font_size = settings_manager.get('general.reading_font_size')
        except:
            font_size = 16
        font = self.font()
        font.setPointSize(font_size)
        self.setFont(font)
    
    def keyPressEvent(self, event):
        """重写按键事件，检测换行并调整行高"""
        super().keyPressEvent(event)
        
        # 检测回车键
        if event.key() == Qt.Key_Return or event.key() == Qt.Key_Enter:
            # print("[DEBUG] 检测到换行，调整行高")
            sys.stdout.flush()
            self._resize_row()
    
    def _resize_row(self):
        """调整行高 - 直接计算并设置"""
        if self._view and hasattr(self._view, 'setRowHeight'):
            from PyQt5.QtGui import QFontMetrics
            from PyQt5.QtCore import QRect
            
            # 获取文本内容
            text = self.toPlainText()
            
            # 计算所需高度
            font = self.font()
            font_metrics = QFontMetrics(font)
            
            # 获取视图宽度
            view_width = self._view.viewport().width()
            
            # 确定是文本行还是注解行
            # 检查模型是否有SideRole
            model = self._index.model()
            side = 0
            if hasattr(model, 'SideRole'):
                side = self._index.data(model.SideRole)
            
            # 根据行类型计算可用宽度
            if side == 0:
                # 文本行，左边距10，右边距10
                available_width = view_width - 20
            else:
                # 注解行，左边距25，右边距10
                available_width = view_width - 35
            
            # 计算文本边界矩形
            text_rect = QRect(0, 0, available_width, 0)
            bounding_rect = font_metrics.boundingRect(text_rect, Qt.TextWordWrap, text)
            
            # 计算所需高度
            # 使用字体的height()方法来更准确地计算高度
            line_height = font_metrics.height()
            
            # 计算实际行数
            lines = bounding_rect.height() // line_height
            if bounding_rect.height() % line_height > 0:
                lines += 1
            
            # 考虑换行符，额外添加行数
            newline_count = text.count('\n\n')
            lines += newline_count
            
            # 字号每提升一次，额外提升行高
            # 基础行高为字体高度，每增加1点字号，额外增加1像素行高
            font_size = font.pointSize()
            base_line_height = line_height
            adjusted_line_height = base_line_height + int((font_size - 8)*0.5)  # 以16号字体为基准
            # adjusted_line_height = base_line_height  # 以16号字体为基准
            adjusted_line_height = max(adjusted_line_height, base_line_height)  # 确保不小于基础行高
            
            # 计算最终高度，确保足够容纳所有行
            # 加上10像素的边距
            required_height = max(lines * adjusted_line_height , 30)
            
            # 直接设置行高
            self._view.setRowHeight(self._index.row(), required_height)
            self._view.viewport().update()


class BookDelegate(QStyledItemDelegate):
    def __init__(self, model, parent=None, data_manager=None):
        super().__init__(parent)
        self.model = model
        self.data_manager = data_manager  # 添加DataManager引用
        self.row_height = 30  # 单行高度
        self.settings_manager = SettingsManager()
        try:
            self.font_size = self.settings_manager.get('general.reading_font_size')
        except:
            self.font_size = 16
        
        # 订阅配置更新事件
        event_bus.subscribe('config_updated', self._on_config_updated)
    

    
    def createEditor(self, parent, option, index):
        """创建编辑器"""
        from PyQt5.QtWidgets import QMenu
        from PyQt5.QtCore import Qt, QSize
        from PyQt5.QtGui import QClipboard
        from PyQt5.QtWidgets import QApplication
        
        # 获取视图对象
        view = parent
        while view and not hasattr(view, 'resizeRowToContents'):
            view = view.parent()
        
        # 创建自定义编辑器
        editor = ResizingTextEdit(parent, index, view)
        
        # 设置编辑器文本
        text = index.data(Qt.DisplayRole)
        if text:
            editor.setPlainText(text)
        
        # 设置自动换行
        editor.setLineWrapMode(QTextEdit.WidgetWidth)
        
        # 监听文本变化，动态更新行高（除了换行外的其他变化）
        def on_text_changed():
            print("[DEBUG] on_text_changed")
            sys.stdout.flush()
            editor._resize_row()
        
        editor.textChanged.connect(on_text_changed)
        
        # 为编辑器添加右键菜单
        editor.setContextMenuPolicy(Qt.CustomContextMenu)
        
        def show_context_menu(pos):
            from components import EditorMenu
            menu = EditorMenu(editor)
            menu.exec_menu(editor.mapToGlobal(pos), editor, index, self.model, self.data_manager)
        
        editor.customContextMenuRequested.connect(show_context_menu)
        
        return editor
    
    def setEditorData(self, editor, index):
        """设置编辑器数据"""
        text = index.data(Qt.DisplayRole)
        if text:
            editor.setPlainText(text)
    
    def _on_config_updated(self, config_data):
        """处理配置更新事件"""
        if 'general.reading_font_size' in config_data:
            new_font_size = config_data['general.reading_font_size']
            if new_font_size != self.font_size:
                self.font_size = new_font_size
                # 通知视图更新
                view = self.parent()
                # 查找实际的BookView对象
                while view and not hasattr(view, 'resizeRowsToContents'):
                    view = view.parent()
                if view and hasattr(view, 'resizeRowsToContents'):
                    # 重新计算所有行的高度
                    view.resizeRowsToContents()
                # 通知视图更新
                if hasattr(self.parent(), 'viewport'):
                    self.parent().viewport().update()
                elif hasattr(self.parent(), 'update'):
                    self.parent().update()
                # 查找并更新所有打开的编辑器的字体大小
                from PyQt5.QtWidgets import QApplication
                for widget in QApplication.allWidgets():
                    if isinstance(widget, ResizingTextEdit):
                        font = widget.font()
                        font.setPointSize(new_font_size)
                        widget.setFont(font)
                        # 重新调整编辑器的行高
                        widget._resize_row()
    
    def sizeHint(self, option, index):
        """根据文本内容动态计算高度"""
        
        # 1. 检查注释隐藏逻辑 (保持不变)
        if hasattr(self.model, 'SideRole'):
            side = index.data(self.model.SideRole)
            if side == 1:
                annotation = self.model.get_annotation(index)
                if annotation and annotation.get_uuid() in self.model.hidden_annotations:
                    return QSize(option.rect.width(), 0)
        else:
            side = 0 # 默认值

        # 2. 获取文本
        text = index.data(Qt.DisplayRole)
        if not text:
            return QSize(option.rect.width(), self.row_height)

        # 3. 使用 self.font_size 确保与编辑模式一致
        font = QFont()
        font.setPointSize(self.font_size)
        font_metrics = QFontMetrics(font)

        # 4. 定义边距 (建议提取为常量或类属性，方便维护)
        # 确保这里的数值与 paint 方法中的绘制坐标一致
        if side == 0:
            margin_left = 10
            margin_right = 10
        else:
            margin_left = 25
            margin_right = 10
            
        available_width = option.rect.width() - (margin_left + margin_right)
        
        # 5. 计算边界矩形
        # 使用 Qt.TextWordWrap 自动换行
        # flags 可以根据需要添加 Qt.AlignLeft | Qt.AlignTop 等
        text_rect = QRect(0, 0, available_width, 0) 
        bounding_rect = font_metrics.boundingRect(text_rect, Qt.TextWordWrap, text)

        # 6. 计算所需高度
        # 使用字体的height()方法来更准确地计算高度
        line_height = font_metrics.height()
        
        # 计算实际行数
        lines = bounding_rect.height() // line_height
        if bounding_rect.height() % line_height > 0:
            lines += 1
        
        # 考虑换行符，额外添加行数
        newline_count = text.count('\n\n')
        lines += newline_count
        
        # 字号每提升一次，额外提升行高
        # 基础行高为字体高度，每增加1点字号，额外增加1像素行高
        font_size = self.font_size
        base_line_height = line_height
        adjusted_line_height = base_line_height + int((font_size - 8) *0.5) # 以16号字体为基准
        # adjusted_line_height = base_line_height # 以16号字体为基准
        adjusted_line_height = max(adjusted_line_height, base_line_height)  # 确保不小于基础行高
        
        # 7. 计算最终高度
        # 加上10像素的边距
        calculated_height = lines * adjusted_line_height + 10
        
        # 确保高度不小于最小行高
        final_height = max(calculated_height, self.row_height)

        return QSize(option.rect.width(), final_height)
    
    def paint(self, painter, option, index):
        """绘制项目，区分文本行和注释行"""
        # 检查是否是注释行且需要隐藏
        side = index.data(self.model.SideRole) if hasattr(self.model, 'SideRole') else 0
        if side == 1:
            annotation = self.model.get_annotation(index)
            if annotation and annotation.get_uuid() in self.model.hidden_annotations:
                return
        
        painter.save()
        
        if side == 0:
            if option.state & QStyle.State_Selected:
                painter.fillRect(option.rect, option.palette.highlight())
            else:
                painter.fillRect(option.rect, QColor(255, 255, 255))
        else:
            if option.state & QStyle.State_Selected:
                painter.fillRect(option.rect, option.palette.highlight())
            else:
                painter.fillRect(option.rect, QColor(245, 248, 250))
        
        text = index.data(Qt.DisplayRole)
        if text:
            if option.state & QStyle.State_Selected:
                painter.setPen(option.palette.highlightedText().color())
            else:
                if side == 0:
                    painter.setPen(QColor(0, 0, 0))
                else:
                    painter.setPen(QColor(100, 100, 100))
            
            # 设置字体大小
            font = painter.font()
            font.setPointSize(self.font_size)
            painter.setFont(font)
            
            if side == 0:
                text_rect = option.rect.adjusted(10, 5, -10, -5)
            else:
                text_rect = option.rect.adjusted(25, 5, -10, -5)
            
            painter.drawText(text_rect, Qt.AlignTop | Qt.TextWordWrap, text)
        else:
            painter.setPen(Qt.lightGray)
            text_rect = option.rect.adjusted(10, 0, -10, 0)
            painter.drawText(text_rect, Qt.AlignVCenter, "(空)")
        
        painter.restore()
    
    def setModelData(self, editor, model, index):
        """设置模型数据"""
        model.setData(index, editor.toPlainText(), Qt.EditRole)
        
        # 编辑完成后，重新计算行高，确保与显示模式一致
        view = editor._view
        if view and hasattr(view, 'resizeRowToContents'):
            # 重新计算当前行的高度
            view.resizeRowToContents(index.row())
            # 通知视图更新
            view.viewport().update()