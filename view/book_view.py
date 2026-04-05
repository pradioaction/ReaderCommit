from PyQt5.QtWidgets import QTableView, QMenu, QApplication
from PyQt5.QtCore import Qt, QPoint, pyqtSignal, QModelIndex
from PyQt5.QtGui import QClipboard
import sys


def debug_log(message):
    """打印调试日志"""
    print(f"[DEBUG] {message}")
    sys.stdout.flush()


class BookView(QTableView):
    bookmark_added = pyqtSignal(dict)
    parse_requested = pyqtSignal(str, str, str, str)  # 解析请求信号
    # 参数：文本, 书本UUID, 段落UUID, 句子UUID
    
    def __init__(self, model, parent=None):
        super().__init__(parent)
        self.setModel(model)
        self.model = model  # 存储模型对象
        self.edit_mode = False  # 编辑模式标志
        self._is_loading_more = False  # 防止重复加载
        self._pending_scroll_row = None  # 待滚动到的全局行号
        
        # 配置视图，实现"去表格化"
        self._configure_view()
        
        # 连接双击事件
        self.doubleClicked.connect(self._on_double_click)
        
        # 连接右键菜单事件
        self.setContextMenuPolicy(Qt.CustomContextMenu)
        self.customContextMenuRequested.connect(self._on_context_menu)
        
        # 连接滚动事件
        self.verticalScrollBar().valueChanged.connect(self._on_scroll)
        
        # 连接模型窗口变化信号
        if hasattr(self.model, 'window_changed'):
            self.model.window_changed.connect(self._on_window_changed)
        
        # 连接模型数据变化信号，以便更新行高
        self.model.dataChanged.connect(self._on_data_changed)
        
        # 初始检查加载
        from PyQt5.QtCore import QTimer
        QTimer.singleShot(100, self._initial_load_initial_check)
    
    def _initial_load_initial_check(self):
        """初始加载检查"""
        debug_log("执行初始加载检查...")
        self._check_and_slide_window()
        
        # 如果有待处理的滚动，执行滚动
        if self._pending_scroll_row is not None:
            self._do_pending_scroll()
    
    def _on_window_changed(self, window_start, window_end):
        """窗口位置变化时的处理"""
        debug_log(f"窗口位置变化: [{window_start}, {window_end})")
        
        # 如果有待处理的滚动，执行滚动
        if self._pending_scroll_row is not None:
            self._do_pending_scroll()
    
    def _on_data_changed(self, top_left, bottom_right):
        """数据变化时的处理，更新行高"""
        # 更新受影响的行的高度
        for row in range(top_left.row(), bottom_right.row() + 1):
            self.resizeRowToContents(row)
        self.viewport().update()
    
    def _do_pending_scroll(self):
        """执行待处理的滚动"""
        if self._pending_scroll_row is None:
            return
        
        global_row = self._pending_scroll_row
        
        # 检查是否在窗口内
        if (hasattr(self.model, 'window_start') and 
            hasattr(self.model, 'window_end') and 
            hasattr(self.model, 'global_to_local_row')):
            
            if self.model.window_start <= global_row < self.model.window_end:
                # 转换为局部行号
                local_row = self.model.global_to_local_row(global_row)
                index = self.model.index(local_row, 0)
                if index.isValid():
                    debug_log(f"执行滚动到局部行: {local_row} (全局行: {global_row})")
                    self.scroll_to_and_center(index)
                    self._pending_scroll_row = None
    
    def _configure_view(self):
        """配置视图"""
        # 隐藏表头
        self.horizontalHeader().setVisible(False)
        self.verticalHeader().setVisible(False)
        
        # 隐藏网格
        self.setShowGrid(False)
        
        # 列宽设置：设置为 Stretch 填满窗口
        self.horizontalHeader().setStretchLastSection(True)
        
        # 使用 Interactive 模式以支持自定义行高（通过 delegate 的 sizeHint 控制），同时支持行高自适应
        self.verticalHeader().setSectionResizeMode(self.verticalHeader().Interactive)
        
        # 选择模式：SelectItems，允许用户只选中半块区域
        self.setSelectionBehavior(self.SelectItems)
        self.setSelectionMode(self.SingleSelection)
        
        # 设置焦点策略为无焦点，移除虚线框
        self.setFocusPolicy(Qt.NoFocus)
        
        # 设置样式
        self.setStyleSheet("""
            QTableView {
                padding: 2px;
                outline: none;
                border: 1px solid #e0e0e0;
            }
            QTableView::item {
                border: none;
                padding: 0px;
                background-color: #f9f9f9;
                selection-background-color: #e3f2fd;
                selection-color: black;
                outline: none;
            }
            QTableView::item:selected {
                background-color: #e3f2fd;
                color: black;
                outline: none;
            }
            QTableView::item:edit {
                background-color: #ffffff;
                border: 1px solid #2196f3;
            }
        """)
        
        # 性能优化设置 - 对于大文件很重要
        self.setUpdatesEnabled(False)  # 暂时禁用更新
        self.setUpdatesEnabled(True)  # 重新启用更新
    
    def _on_scroll(self, value):
        """滚动事件处理"""
        if self._is_loading_more:
            return
        
        # 检查并滑动窗口
        self._check_and_slide_window()
    
    def _check_and_slide_window(self):
        """检查并滑动窗口"""
        if self._is_loading_more:
            return
        
        # 获取可见的底部索引
        viewport_rect = self.viewport().rect()
        bottom_right = self.indexAt(viewport_rect.bottomRight())
        
        if not bottom_right.isValid():
            return
        
        current_local_row = bottom_right.row()
        
        # 调用模型检查并滑动窗口
        if hasattr(self.model, 'check_and_slide_window'):
            self._is_loading_more = True
            try:
                self.model.check_and_slide_window(current_local_row)
            finally:
                self._is_loading_more = False
    
    def _on_double_click(self, index):
        """双击事件处理，切换编辑模式"""
        # 不再区分文本行和注解行，所有行都支持编辑
        if not self.edit_mode:
            # 进入编辑模式
            self.edit_mode = True
            self.edit(index)
        else:
            # 退出编辑模式
            self.edit_mode = False
            self.closePersistentEditor(index)
    
    def _on_context_menu(self, pos):
        """右键菜单事件处理"""
        # 获取当前索引
        index = self.indexAt(pos)
        if not index.isValid():
            return
        
        # 不再区分文本行和注解行，所有行都显示完整菜单
        menu = QMenu(self)
        
        # 检查是否处于编辑模式
        if self.edit_mode:
            # 编辑模式下添加"添加书签"选项
            send_action = menu.addAction("添加书签")
            copy_action = menu.addAction("复制")
        else:
            # 阅读模式下添加"添加书签"选项
            send_action = menu.addAction("添加书签")
            copy_action = menu.addAction("复制")
            parse_action = menu.addAction("解析")
        
        # 初始化动作变量
        hide_action = None
        show_action = None
        
        # 获取全局行号来判断是否为句子行
        local_row = index.row()
        global_row = local_row
        if hasattr(self.model, 'local_to_global_row'):
            global_row = self.model.local_to_global_row(local_row)
        
        # 检查是否为偶数行（全局行号）
        if global_row % 2 == 0:
            # 为偶数行添加"隐藏注解"和"显示注解"选项
            menu.addSeparator()
            hide_action = menu.addAction("隐藏注解")
            show_action = menu.addAction("显示注解")
        
        # 处理菜单动作
        def handle_menu_action(action_type):
            if action_type == 'send':
                # 获取选中的文本和坐标
                selected_text = self.get_selected_text()
                # 即使selected_text为空，也执行发送操作
                # 获取单元格坐标
                rect = self.visualRect(index)
                # 发送数据到模型，默认选择范围为整个文本
                text = index.data(Qt.DisplayRole) or ""
                selection_start = text.find(selected_text)
                selection_end = selection_start + len(selected_text)
                # 添加书签
                bookmark_info = self.model.add_bookmark(selected_text, rect, index, selection_start, selection_end)
                # 发出信号通知添加书签
                if hasattr(self, 'bookmark_added'):
                    self.bookmark_added.emit(bookmark_info)
            elif action_type == 'copy':
                self.copy()
            elif action_type == 'parse':
                # 解析文本
                text = index.data(Qt.DisplayRole) or ""
                # 获取UUID信息
                book_uuid = ""
                paragraph_uuid = ""
                sentence_uuid = ""
                
                # 尝试从模型获取UUID信息
                if hasattr(self.model, 'get_sentence_uuids'):
                    try:
                        # 获取全局行号
                        local_row = index.row()
                        global_row = local_row
                        if hasattr(self.model, 'local_to_global_row'):
                            global_row = self.model.local_to_global_row(local_row)
                        
                        # 计算句子索引
                        sentence_index = global_row // 2
                        if sentence_index >= 0:
                            uuids = self.model.get_sentence_uuids(sentence_index)
                            if uuids:
                                book_uuid = uuids.get('book_uuid', '')
                                paragraph_uuid = uuids.get('paragraph_uuid', '')
                                sentence_uuid = uuids.get('sentence_uuid', '')
                    except Exception as e:
                        debug_log(f"获取UUID信息失败: {e}")
                
                # 发出解析请求信号
                debug_log(f"BookView: 发出解析请求 - 文本: {text[:50]}... 书籍UUID: {book_uuid} 段落UUID: {paragraph_uuid} 句子UUID: {sentence_uuid}")
                self.parse_requested.emit(text, book_uuid, paragraph_uuid, sentence_uuid)
        
        # 执行菜单
        if not (hide_action or show_action):
            # 没有额外选项，使用ContextMenu
            from components import ContextMenu
            context_menu = ContextMenu(self, is_edit_mode=self.edit_mode)
            context_menu.exec_menu(self.mapToGlobal(pos), handle_menu_action)
        else:
            # 有额外选项，使用原菜单
            action = menu.exec_(self.mapToGlobal(pos))
            if action == send_action:
                handle_menu_action('send')
            elif action == copy_action:
                handle_menu_action('copy')
            elif not self.edit_mode and 'parse_action' in locals() and action == parse_action:
                handle_menu_action('parse')
            elif hide_action and action == hide_action:
                # 隐藏注解
                self._hide_annotation(index)
            elif show_action and action == show_action:
                # 显示注解
                self._show_annotation(index)
    
    def get_selected_text(self):
        """获取选中的文本"""
        # 由于QTableView的选择机制，我们需要获取当前选中的索引
        selected_indexes = self.selectedIndexes()
        if not selected_indexes:
            return ""
        
        index = selected_indexes[0]
        return index.data(Qt.DisplayRole) or ""
    
    def copy(self):
        """复制选中的文本到剪贴板"""
        selected_text = self.get_selected_text()
        if selected_text:
            clipboard = QApplication.clipboard()
            clipboard.setText(selected_text)
    
    def _hide_annotation(self, index):
        """隐藏当前行的注解"""
        try:
            if not index.isValid():
                debug_log("无效的索引，无法隐藏注解")
                return
            
            # 调用模型的hide_annotation方法
            self.model.hide_annotation(index)
            # 获取注解行索引
            local_row = index.row()
            global_row = local_row
            if hasattr(self.model, 'local_to_global_row'):
                global_row = self.model.local_to_global_row(local_row)
            # 计算注解的全局行号
            if global_row % 2 == 0:
                annotation_global_row = global_row + 1
            else:
                annotation_global_row = global_row
            # 转换回局部行号
            if hasattr(self.model, 'global_to_local_row'):
                annotation_local_row = self.model.global_to_local_row(annotation_global_row)
            else:
                annotation_local_row = annotation_global_row
            # 更新行高
            if 0 <= annotation_local_row < self.model.rowCount(QModelIndex()):
                self.resizeRowToContents(annotation_local_row)
            # 强制更新视图
            self.viewport().update()
        except Exception as e:
            debug_log(f"隐藏注解时发生错误: {e}")
    
    def _show_annotation(self, index):
        """显示当前行的注解"""
        try:
            if not index.isValid():
                debug_log("无效的索引，无法显示注解")
                return
            
            # 调用模型的show_annotation方法
            self.model.show_annotation(index)
            # 获取注解行索引
            local_row = index.row()
            global_row = local_row
            if hasattr(self.model, 'local_to_global_row'):
                global_row = self.model.local_to_global_row(local_row)
            # 计算注解的全局行号
            if global_row % 2 == 0:
                annotation_global_row = global_row + 1
            else:
                annotation_global_row = global_row
            # 转换回局部行号
            if hasattr(self.model, 'global_to_local_row'):
                annotation_local_row = self.model.global_to_local_row(annotation_global_row)
            else:
                annotation_local_row = annotation_global_row
            # 更新行高
            if 0 <= annotation_local_row < self.model.rowCount(QModelIndex()):
                self.resizeRowToContents(annotation_local_row)
            # 强制更新视图
            self.viewport().update()
        except Exception as e:
            debug_log(f"显示注解时发生错误: {e}")
    
    def scroll_to_and_center(self, index):
        """滚动到指定索引并居中显示"""
        if not index.isValid():
            return
        
        # 滚动到该索引位置
        self.scrollTo(index, self.PositionAtCenter)
        
        # 选中该索引
        self.setCurrentIndex(index)
    
    def jump_to_global_row(self, global_row):
        """跳转到指定的全局行（用于书签跳转）"""
        debug_log(f"请求跳转到全局行: {global_row}")
        
        # 检查模型是否支持滑动窗口
        if not hasattr(self.model, 'jump_to_row'):
            # 不支持滑动窗口，直接转换为局部行号
            index = self.model.index(global_row, 0)
            if index.isValid():
                self.scroll_to_and_center(index)
            return
        
        # 先让模型调整窗口
        self.model.jump_to_row(global_row)
        
        # 设置待处理的滚动
        self._pending_scroll_row = global_row
        
        # 延迟执行滚动，等待窗口调整完成
        from PyQt5.QtCore import QTimer
        QTimer.singleShot(50, self._do_pending_scroll)
    
    def resizeEvent(self, event):
        """重写resizeEvent方法，在窗口尺寸变化时重新计算行高"""
        super().resizeEvent(event)
        self.resizeRowsToContents()
    
    def setModel(self, model):
        """重写setModel方法，设置模型后进行初始加载检查"""
        super().setModel(model)
        self.model = model
        
        # 连接模型窗口变化信号
        if hasattr(self.model, 'window_changed'):
            try:
                self.model.window_changed.disconnect(self._on_window_changed)
            except:
                pass
            self.model.window_changed.connect(self._on_window_changed)
        
        # 延迟执行初始加载检查
        from PyQt5.QtCore import QTimer
        QTimer.singleShot(100, self._initial_load_initial_check)
