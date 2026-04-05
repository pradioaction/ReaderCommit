from PyQt5.QtWidgets import QWidget, QVBoxLayout, QStackedWidget, QLabel, QMessageBox
from PyQt5.QtCore import QSize, Qt
from PyQt5.QtGui import QFont
from components import PanelTitleBar, TabbedPanelTitleBar
from .book_view import BookView
from .book_delegate import BookDelegate
from core.event_bus import event_bus


class TextView(QWidget):
    """
    文本编辑器视图类，继承自QWidget
    
    该类提供了一个文本编辑器界面，用于显示和编辑书籍内容。
    支持多种类型的视图，包括BookView和其他自定义视图。
    
    核心特性:
        - 堆叠式页面管理（支持多种视图类型）
        - 集成BookView和BookDelegate显示和编辑内容
        - 支持动态设置BookModel
        - 美观的空白状态提示界面
        - 可扩展的视图注册机制
    """
    
    def __init__(self, use_tabs=False):
        """
        初始化TextView实例
        
        创建垂直布局、标题栏和堆叠窗口组件，并初始化页面。
        默认显示提示页面。同时初始化模式标志位和视图管理器。
        
        参数:
            use_tabs (bool): 是否使用标签栏，默认为False
            
        副作用:
            初始化UI组件，创建提示页和内容页
            
        异常:
            无
        """
        super().__init__()
        self.use_tabs = use_tabs
        self.tabbed_title_bar = None
        self.data_manager = None  # 存储DataManager引用
        self.bookmark_signal_connected = False  # 标记书签信号是否已连接
        
        # 视图管理
        self.views = {}
        self.current_view_type = None
        
        # 订阅翻译相关事件
        event_bus.subscribe('translation_completed', self._on_translation_completed)
        event_bus.subscribe('translation_failed', self._on_translation_failed)
        
        main_layout = QVBoxLayout()
        self.setLayout(main_layout)
        
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        if use_tabs:
            self.tabbed_title_bar = TabbedPanelTitleBar("编辑器")
            main_layout.addWidget(self.tabbed_title_bar)
        else:
            title_bar = PanelTitleBar("编辑器")
            main_layout.addWidget(title_bar)
        
        self.stacked_widget = QStackedWidget()
        main_layout.addWidget(self.stacked_widget)
        
        # 创建默认页面
        self.create_placeholder_page()
        self.create_book_view_page()
        
        self.show_placeholder()
        
        self.shadow_mode = False
        self.follow_mode = False

    def create_placeholder_page(self):
        """
        创建提示页面
        
        创建一个空白状态页面，显示"请加载文件以开始编辑"的提示信息。
        使用美观的样式设计。
        
        参数:
            无
            
        返回:
            无
            
        副作用:
            创建并添加占位符页面到堆叠窗口，并注册到视图管理系统
            
        异常:
            无
        """
        placeholder_widget = QWidget()
        layout = QVBoxLayout()
        placeholder_widget.setLayout(layout)
        
        self.placeholder_label = QLabel("请加载文件以开始编辑")
        self.placeholder_label.setAlignment(Qt.AlignCenter)
        
        font = QFont()
        font.setPointSize(14)
        self.placeholder_label.setFont(font)
        
        self.placeholder_label.setStyleSheet("""
            QLabel {
                color: #666666;
                padding: 30px;
                background-color: #f5f7fa;
                border-radius: 8px;
                border: 2px dashed #d0d7e3;
            }
        """)
        
        placeholder_widget.setStyleSheet("QWidget { background-color: #f0f2f5; }")
        
        layout.addWidget(self.placeholder_label)
        self.stacked_widget.addWidget(placeholder_widget)
        
        # 注册占位符视图
        self.views["placeholder"] = {
            "widget": placeholder_widget,
            "index": 0,  # 占位符页面始终在索引0
            "type": "placeholder"
        }

    def create_book_view_page(self):
        """
        创建书籍视图页面
        
        创建包含BookView组件的内容页面，用于显示和编辑书籍内容。
        使用测试数据初始化视图，并设置委托。包含防御性编程措施。
        
        参数:
            无
            
        返回:
            无
            
        副作用:
            创建并添加内容页面到堆叠窗口，初始化model、book_view和delegate属性
            
        异常:
            无（异常被捕获并处理）
        """
        content_widget = QWidget()
        layout = QVBoxLayout()
        content_widget.setLayout(layout)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        
        try:
            from BookItem import BookItem
            book = BookItem()
            
            if not book:
                print("[警告] 测试数据创建失败，使用空模型")
            
            from BookItem import BookModel
            self.model = BookModel(book)
            
            self.book_view = BookView(self.model, parent=self)
            
            self.delegate = BookDelegate(self.model, data_manager=None)
            self.book_view.setItemDelegate(self.delegate)
            
            layout.addWidget(self.book_view)
            self.stacked_widget.addWidget(content_widget)
            
            # 注册书籍视图
            self.views["book"] = {
                "widget": content_widget,
                "index": self.stacked_widget.indexOf(content_widget),
                "type": "book"
            }
            
        except Exception as e:
            print(f"[错误] 创建书籍视图页面失败: {e}")
            import traceback
            traceback.print_exc()
            self.show_placeholder()
    
    def register_view(self, view_type, widget, title=""):
        """
        注册新视图
        
        注册一个新的视图到TextView中，使其可以被切换显示。
        
        参数:
            view_type (str): 视图类型标识符
            widget (QWidget): 要注册的视图 widget
            title (str): 视图标题
            
        返回:
            bool: 注册成功返回True，失败返回False
        """
        try:
            # 检查视图类型是否已存在
            if view_type in self.views:
                print(f"[警告] 视图类型 {view_type} 已存在")
                return False
            
            # 添加到堆叠窗口
            self.stacked_widget.addWidget(widget)
            index = self.stacked_widget.indexOf(widget)
            
            # 注册视图
            self.views[view_type] = {
                "widget": widget,
                "index": index,
                "type": view_type,
                "title": title
            }
            
            print(f"[调试] 视图 {view_type} 注册成功")
            return True
        except Exception as e:
            print(f"[错误] 注册视图失败: {e}")
            return False
    
    def unregister_view(self, view_type):
        """
        注销视图
        
        从TextView中注销指定类型的视图。
        
        参数:
            view_type (str): 视图类型标识符
            
        返回:
            bool: 注销成功返回True，失败返回False
        """
        try:
            if view_type not in self.views:
                print(f"[警告] 视图类型 {view_type} 不存在")
                return False
            
            # 获取视图信息
            view_info = self.views[view_type]
            widget = view_info["widget"]
            
            # 从堆叠窗口中移除
            self.stacked_widget.removeWidget(widget)
            widget.deleteLater()
            
            # 从视图字典中删除
            del self.views[view_type]
            
            print(f"[调试] 视图 {view_type} 注销成功")
            return True
        except Exception as e:
            print(f"[错误] 注销视图失败: {e}")
            return False
    
    def show_view(self, view_type):
        """
        显示指定类型的视图
        
        参数:
            view_type (str): 视图类型标识符
            
        返回:
            bool: 显示成功返回True，失败返回False
        """
        try:
            if view_type == "placeholder":
                self.show_placeholder()
                self.current_view_type = "placeholder"
                return True
            
            if view_type not in self.views:
                print(f"[警告] 视图类型 {view_type} 不存在")
                return False
            
            # 显示视图
            view_info = self.views[view_type]
            self.stacked_widget.setCurrentIndex(view_info["index"])
            self.current_view_type = view_type
            
            print(f"[调试] 显示视图 {view_type}")
            return True
        except Exception as e:
            print(f"[错误] 显示视图失败: {e}")
            return False
    


    def show_placeholder(self):
        """
        显示提示页面
        
        切换堆叠窗口到提示页面（索引0）。
        
        参数:
            无
            
        返回:
            无
            
        副作用:
            切换堆叠窗口的当前页面
            
        异常:
            无
        """
        self.stacked_widget.setCurrentIndex(0)
    
    def show_content(self):
        """
        显示内容页面
        
        切换到书籍视图页面。
        
        参数:
            无
            
        返回:
            无
            
        副作用:
            切换到书籍视图页面
            
        异常:
            无
        """
        self.show_view("book")
    
    def set_book_model(self, book_model):
        """
        设置新的BookModel
        
        替换当前显示的BookModel，并更新视图和委托。
        成功设置后切换到书籍视图页面。
        
        参数:
            book_model (BookModel): 要显示的新书籍模型
            
        返回:
            无
            
        副作用:
            更新model、book_view和delegate，切换到书籍视图页面
            
        异常:
            无（异常被捕获并打印）
        """
        try:
            if not hasattr(self, 'book_view') or self.book_view is None:
                print("[错误] book_view 尚未初始化")
                return

            print("[DEBUG] 开始设置BookModel...")
            self.model = book_model
            
            print("[DEBUG] 创建新的委托...")
            self.delegate = BookDelegate(self.model, data_manager=self.data_manager)
            
            print("[DEBUG] 设置新的model到view...")
            self.book_view.setModel(self.model)
            
            print("[DEBUG] 设置委托...")
            self.book_view.setItemDelegate(self.delegate)
            
            # 连接数据编辑信号，标记文件为未保存状态
            if hasattr(self.model, 'data_edited') and hasattr(self, 'data_manager') and self.data_manager:
                self.model.data_edited.connect(self.data_manager.mark_file_dirty)
            
            # 只在首次连接书签信号
            if not self.bookmark_signal_connected and hasattr(self, 'data_manager') and self.data_manager:
                self.book_view.bookmark_added.connect(self.data_manager.add_bookmark)
                self.bookmark_signal_connected = True
            
            # 连接解析请求信号
            print("[DEBUG] 连接解析请求信号...")
            if hasattr(self.book_view, 'parse_requested'):
                # 先断开旧的连接
                try:
                    self.book_view.parse_requested.disconnect(self._on_parse_requested)
                except:
                    pass
                # 连接新的信号
                self.book_view.parse_requested.connect(self._on_parse_requested)
                print("[DEBUG] 解析请求信号连接成功")
            
            print("[DEBUG] 显示书籍视图页面...")
            self.show_view("book")
            
            print("[DEBUG] BookModel设置完成!")
        except Exception as e:
            print(f"设置BookModel错误: {e}")
            import traceback
            traceback.print_exc()

    def sizeHint(self):
        """
        返回建议的组件大小
        
        提供组件的建议尺寸，用于布局管理。
        
        参数:
            无
            
        返回:
            QSize: 建议的组件大小（500x300）
            
        副作用:
            无
            
        异常:
            无
        """
        return QSize(500, 300)
    
    def connect_data_manager(self, data_manager):
        """
        连接DataManager
        
        监听DataManager的data_loaded信号，当文档加载或切换时更新TextView显示。
        如果启用了标签栏，同时连接标签栏到DataManager。
        同时连接bookmark_added信号以添加书签。
        
        参数:
            data_manager (DataManager): 数据管理器实例
            
        副作用:
            连接DataManager的data_loaded信号到相应槽函数
            初始化显示当前打开的文档（如果有）
            如果有标签栏，连接标签栏到DataManager
            连接bookmark_added信号到add_bookmark方法
        """
        self.data_manager = data_manager
        
        data_manager.data_loaded.connect(self._on_data_loaded)
        data_manager.all_files_closed.connect(self._on_all_files_closed)
        
        if self.use_tabs and self.tabbed_title_bar:
            self.tabbed_title_bar.connect_data_manager(data_manager)
        
        # 只在首次连接书签信号
        if not self.bookmark_signal_connected and hasattr(self, 'book_view') and self.book_view:
            self.book_view.bookmark_added.connect(data_manager.add_bookmark)
            self.bookmark_signal_connected = True
        
        current_book_model = data_manager.get_current_book_model()
        if current_book_model:
            self.set_book_model(current_book_model)
        else:
            self.show_placeholder()
    
    def _on_all_files_closed(self):
        """所有文件关闭时的槽函数"""
        self.show_placeholder()
    
    def _on_data_loaded(self, file_path):
        """
        数据加载时的槽函数
        
        当DataManager发出data_loaded信号时调用，更新TextView显示。
        
        参数:
            file_path (str): 加载的文件路径
            
        副作用:
            从DataManager获取当前book_model并更新显示
        """
        if self.data_manager:
            book_model = self.data_manager.get_current_book_model()
            if book_model:
                self.set_book_model(book_model)
            else:
                self.show_placeholder()
    
    def _on_parse_requested(self, text, book_uuid, paragraph_uuid, sentence_uuid):
        """
        处理解析请求信号
        
        当BookView发出parse_requested信号时调用，通过事件总线启动翻译服务
        
        参数:
            text (str): 待翻译的文本
            book_uuid (str): 书籍UUID
            paragraph_uuid (str): 段落UUID
            sentence_uuid (str): 句子UUID
        """
        print(f"TextView: 收到解析请求 - 文本: {text[:50]}... 书籍UUID: {book_uuid} 段落UUID: {paragraph_uuid} 句子UUID: {sentence_uuid}")
        
        try:
            # 通过事件总线发布翻译请求
            translation_data = {
                'text': text,
                'book_uuid': book_uuid,
                'paragraph_uuid': paragraph_uuid,
                'sentence_uuid': sentence_uuid
            }
            print("TextView: 发布翻译请求事件...")
            event_bus.publish('translation_request', translation_data)
        except Exception as e:
            print(f"TextView: 发布翻译请求失败: {e}")
            import traceback
            traceback.print_exc()
    
    def _on_translation_completed(self, result_data):
        """
        处理翻译完成事件
        
        当翻译服务完成翻译时调用，将结果添加为注解
        
        参数:
            result_data (dict): 翻译结果数据
        """
        if not isinstance(result_data, dict):
            return
        
        result = result_data.get('result', '')
        book_uuid = result_data.get('book_uuid', '')
        paragraph_uuid = result_data.get('paragraph_uuid', '')
        sentence_uuid = result_data.get('sentence_uuid', '')
        service_type = result_data.get('service_type', '')
        
        print(f"TextView: 收到翻译结果 - 服务: {service_type} 结果: {result[:50]}...")
        
        try:
            if self.data_manager:
                # 调用DataManager添加注解
                success = self.data_manager.add_annotation(book_uuid, paragraph_uuid, sentence_uuid, result, service_type)
                if success:
                    print("TextView: 注解添加成功")
                else:
                    print("TextView: 注解添加失败")
        except Exception as e:
            print(f"TextView: 添加注解失败: {e}")
            import traceback
            traceback.print_exc()
    
    def _on_translation_failed(self, error_data):
        """
        处理翻译失败事件
        
        当翻译服务失败时调用，显示错误信息
        
        参数:
            error_data (dict): 错误数据
        """
        if not isinstance(error_data, dict):
            return
        
        error_message = error_data.get('error_message', '')
        book_uuid = error_data.get('book_uuid', '')
        paragraph_uuid = error_data.get('paragraph_uuid', '')
        sentence_uuid = error_data.get('sentence_uuid', '')
        service_type = error_data.get('service_type', '')
        
        print(f"TextView: 翻译失败 - 服务: {service_type} 错误: {error_message}")
        
        # 显示错误提示
        QMessageBox.warning(
            self,
            "翻译失败",
            f"翻译服务失败: {error_message}",
            QMessageBox.Ok
        )
    
    def jump_to_bookmark(self, bookmark):
        """跳转到指定书签位置"""
        try:
            if not hasattr(self, 'book_view') or not self.book_view:
                return
            
            if not hasattr(self, 'model') or not self.model:
                return
            
            print(f"\n=== 开始跳转到书签 ===")
            print(f"书签信息: {bookmark}")
            
            # 从书签信息获取数据
            sentence_uuid = bookmark.get('sentence_uuid')
            index_row = bookmark.get('index_row', 0)
            
            print(f"获取到: sentence_uuid={sentence_uuid}, index_row={index_row}")
            
            target_row = None
            
            # 首先尝试通过index_row获取句子，验证UUID是否匹配
            if index_row is not None:
                try:
                    local_row = self.model.global_to_local_row(index_row)
                    index = self.model.index(local_row, 0)
                    if index.isValid():
                        sentence = self.model.get_sentence(index)
                        if sentence and sentence.get_uuid() == sentence_uuid:
                            print(f"UUID匹配，直接使用index_row: {index_row}")
                            target_row = index_row
                except Exception as e:
                    print(f"验证index_row时出错: {e}")
            
            # 如果UUID不匹配，尝试通过UUID查找正确的行号
            if target_row is None and sentence_uuid:
                print(f"UUID不匹配或验证失败，尝试通过UUID查找...")
                if index_row is not None:
                    try:
                        local_row = self.model.global_to_local_row(index_row)
                        index = self.model.index(local_row, 0)
                        found_row = self.model.find_global_row_by_uuid_index(sentence_uuid, index)
                    except Exception as e:
                        print(f"使用index查找时出错: {e}")
                        found_row = None
                else:
                    found_row = None
                
                if found_row is None:
                    found_row = self.model.find_global_row_by_uuid(sentence_uuid)
                
                if found_row is not None:
                    print(f"通过UUID找到正确的行号: {found_row}")
                    target_row = found_row
                    # 更新书签中的index_row
                    bookmark['index_row'] = found_row
                else:
                    print(f"未找到UUID对应的句子: {sentence_uuid}")
            
            # 执行跳转
            if target_row is not None:
                print(f"跳转到全局行号: {target_row}")
                # 调用 BookView 的 jump_to_global_row 方法
                if hasattr(self.book_view, 'jump_to_global_row'):
                    self.book_view.jump_to_global_row(target_row)
                else:
                    # 兼容旧版本
                    local_row = self.model.global_to_local_row(target_row)
                    index = self.model.index(local_row, 0)
                    if index.isValid():
                        self.book_view.scroll_to_and_center(index)
                print(f"跳转完成")
            else:
                print(f"无法找到目标位置，显示错误提示")
                QMessageBox.warning(
                    self,
                    "书签定位失败",
                    "无法找到书签对应的句子位置。可能该句子已被删除或修改。",
                    QMessageBox.Ok
                )
            
            print(f"=== 书签跳转结束 ===\n")
                
        except Exception as e:
            print(f"跳转到书签失败: {e}")
            import traceback
            traceback.print_exc()
            QMessageBox.critical(
                self,
                "错误",
                f"跳转书签时发生错误: {e}",
                QMessageBox.Ok
            )