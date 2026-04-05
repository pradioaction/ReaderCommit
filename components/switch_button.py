
from PyQt5.QtWidgets import QWidget
from PyQt5.QtCore import Qt, QTimer, pyqtSignal, QRectF, QPropertyAnimation, QEasingCurve
from PyQt5.QtGui import QPainter, QColor, QPen, QPainterPath


class SwitchButton(QWidget):
    """自定义开关按钮组件"""
    
    statusChanged = pyqtSignal(bool)
    
    def __init__(self, parent=None):
        super().__init__(parent)
        
        # 基础配置
        self._space = 2
        self._radius = 5
        self._checked = False
        self._show_text = False
        self._show_circle = True
        self._animation = True
        
        # 颜色配置
        self._bg_color_on = QColor(102, 205, 170)
        self._bg_color_off = QColor(190, 190, 190)
        self._slider_color_on = QColor(255, 255, 255)
        self._slider_color_off = QColor(255, 255, 255)
        self._text_color = QColor(255, 255, 255)
        
        # 文字配置
        self._text_on = "开启"
        self._text_off = "关闭"
        
        # 动画配置 - 使用属性动画
        self._slider_position = 0.0
        
        # 设置固定大小
        self.setFixedSize(60, 30)
        self.setMinimumSize(60, 30)
    
    def paintEvent(self, event):
        """绘制事件"""
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        
        # 绘制背景
        self._draw_background(painter)
        
        # 绘制滑块
        self._draw_slider(painter)
    
    def _draw_background(self, painter):
        """绘制背景"""
        painter.save()
        painter.setPen(Qt.NoPen)
        
        bg_color = self._bg_color_on if self._checked else self._bg_color_off
        if not self.isEnabled():
            bg_color.setAlpha(150)
        
        painter.setBrush(bg_color)
        
        rect = self.rect()
        side = min(rect.width(), rect.height())
        
        # 绘制圆角背景 - 使用 QRectF
        path = QPainterPath()
        path.addRoundedRect(QRectF(rect), side / 2, side / 2)
        painter.drawPath(path)
        
        # 绘制文字
        if self._show_text:
            slider_width = side - self._space * 2 - 5
            painter.setPen(QPen(self._text_color))
            
            if self._checked:
                text_rect = rect.adjusted(0, 0, -slider_width, 0)
                painter.drawText(text_rect, Qt.AlignCenter, self._text_on)
            else:
                text_rect = rect.adjusted(slider_width, 0, 0, 0)
                painter.drawText(text_rect, Qt.AlignCenter, self._text_off)
        
        painter.restore()
    
    def _draw_slider(self, painter):
        """绘制滑块"""
        painter.save()
        painter.setPen(Qt.NoPen)
        
        rect = self.rect()
        side = min(rect.width(), rect.height())
        slider_size = side - self._space * 2
        
        # 计算滑块位置 - 使用属性值而不是复杂的动画逻辑
        if self._checked:
            slider_x = rect.width() - slider_size - self._space
        else:
            slider_x = self._space
        
        slider_y = self._space
        
        slider_color = self._slider_color_on if self._checked else self._slider_color_off
        painter.setBrush(slider_color)
        
        if self._show_circle:
            # 绘制完美的圆形滑块
            center_x = slider_x + slider_size / 2
            center_y = slider_y + slider_size / 2
            radius = slider_size / 2
            
            path = QPainterPath()
            path.addEllipse(QRectF(center_x - radius, center_y - radius, slider_size, slider_size))
            painter.drawPath(path)
        else:
            # 绘制圆角矩形滑块
            slider_rect = rect.adjusted(int(slider_x), int(self._space), int(slider_x + slider_size), -int(self._space))
            path = QPainterPath()
            path.addRoundedRect(QRectF(slider_rect), self._radius, self._radius)
            painter.drawPath(path)
        
        painter.restore()
    
    def mousePressEvent(self, event):
        """鼠标点击事件"""
        if event.button() == Qt.LeftButton and self.isEnabled():
            self.toggle()
    
    def toggle(self):
        """切换状态"""
        self.setChecked(not self._checked)
    
    # 属性设置和获取方法
    def setChecked(self, checked):
        """设置选中状态 - Qt 标准方法"""
        if self._checked != checked:
            self._checked = checked
            self.statusChanged.emit(self._checked)
            self.update()
    
    def isChecked(self):
        """获取选中状态 - Qt 标准方法"""
        return self._checked
    
    def set_checked(self, checked):
        """设置选中状态 - 保留旧方法名以保持向后兼容"""
        self.setChecked(checked)
    
    def is_checked(self):
        """获取选中状态 - 保留旧方法名以保持向后兼容"""
        return self.isChecked()
    
    def set_space(self, space):
        """设置滑块间距"""
        self._space = space
        self.update()
    
    def get_space(self):
        """获取滑块间距"""
        return self._space
    
    def set_radius(self, radius):
        """设置圆角半径"""
        self._radius = radius
        self.update()
    
    def get_radius(self):
        """获取圆角半径"""
        return self._radius
    
    def set_show_text(self, show):
        """设置是否显示文字"""
        self._show_text = show
        self.update()
    
    def get_show_text(self):
        """获取是否显示文字"""
        return self._show_text
    
    def set_show_circle(self, show):
        """设置是否显示圆形滑块"""
        self._show_circle = show
        self.update()
    
    def get_show_circle(self):
        """获取是否显示圆形滑块"""
        return self._show_circle
    
    def set_animation(self, animation):
        """设置是否使用动画"""
        self._animation = animation
    
    def get_animation(self):
        """获取是否使用动画"""
        return self._animation
    
    def set_bg_color_on(self, color):
        """设置开启时的背景色"""
        self._bg_color_on = color
        self.update()
    
    def get_bg_color_on(self):
        """获取开启时的背景色"""
        return self._bg_color_on
    
    def set_bg_color_off(self, color):
        """设置关闭时的背景色"""
        self._bg_color_off = color
        self.update()
    
    def get_bg_color_off(self):
        """获取关闭时的背景色"""
        return self._bg_color_off
    
    def set_slider_color_on(self, color):
        """设置开启时的滑块色"""
        self._slider_color_on = color
        self.update()
    
    def get_slider_color_on(self):
        """获取开启时的滑块色"""
        return self._slider_color_on
    
    def set_slider_color_off(self, color):
        """设置关闭时的滑块色"""
        self._slider_color_off = color
        self.update()
    
    def get_slider_color_off(self):
        """获取关闭时的滑块色"""
        return self._slider_color_off
    
    def set_text_color(self, color):
        """设置文字颜色"""
        self._text_color = color
        self.update()
    
    def get_text_color(self):
        """获取文字颜色"""
        return self._text_color
    
    def set_text_on(self, text):
        """设置开启时的文字"""
        self._text_on = text
        self.update()
    
    def get_text_on(self):
        """获取开启时的文字"""
        return self._text_on
    
    def set_text_off(self, text):
        """设置关闭时的文字"""
        self._text_off = text
        self.update()
    
    def get_text_off(self):
        """获取关闭时的文字"""
        return self._text_off
