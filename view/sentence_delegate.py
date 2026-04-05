from PyQt5.QtWidgets import QStyledItemDelegate, QWidget, QVBoxLayout, QTextEdit, QStyleOptionViewItem
from PyQt5.QtCore import QSize, Qt

class SentenceDelegate(QStyledItemDelegate):
    def __init__(self, model, parent=None):
        super().__init__(parent)
        self.model = model
    
    def paint(self, painter, option, index):
        # 绘制委托
        super().paint(painter, option, index)
    
    def sizeHint(self, option, index):
        # 计算大小
        size = super().sizeHint(option, index)
        
        # 如果有注解，增加高度
        annotation = self.model.get_annotation(index)
        if annotation:
            size.setHeight(size.height() + 40)  # 为注解预留空间
        
        return size
    
    def createEditor(self, parent, option, index):
        # 创建编辑器
        editor = QWidget(parent)
        layout = QVBoxLayout()
        editor.setLayout(layout)
        
        # 句子编辑器
        sentence_edit = QTextEdit()
        sentence_edit.setReadOnly(True)
        sentence_edit.setStyleSheet("border: none;")
        layout.addWidget(sentence_edit)
        
        # 注解编辑器
        annotation = self.model.get_annotation(index)
        if annotation:
            annotation_edit = QTextEdit()
            annotation_edit.setPlainText(annotation.get_text())
            annotation_edit.setReadOnly(True)
            annotation_edit.setStyleSheet("border: 1px solid #e0e0e0; border-radius: 2px; padding: 4px; margin-top: 4px;")
            layout.addWidget(annotation_edit)
        
        return editor
    
    def setEditorData(self, editor, index):
        # 设置编辑器数据
        sentence = self.model.get_sentence(index)
        if sentence:
            sentence_edit = editor.layout().itemAt(0).widget()
            sentence_edit.setPlainText(sentence.get_text())
            
            # 设置注解数据
            annotation = self.model.get_annotation(index)
            if annotation and editor.layout().count() > 1:
                annotation_edit = editor.layout().itemAt(1).widget()
                annotation_edit.setPlainText(annotation.get_text())
    
    def setModelData(self, editor, model, index):
        # 从编辑器设置模型数据
        # 由于是只读模式，这里不需要实现
        pass
