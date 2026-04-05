# 文档标签页切换功能 - 验证检查清单

## DocumentTabBar验证
- [x] DocumentTabBar类成功创建在components/document_tab_bar.py
- [x] 继承自QTabBar或功能等效
- [x] 支持add_tab方法添加标签，接受文件路径
- [x] 支持remove_tab方法移除标签，接受文件路径
- [x] 发出tab_clicked信号当点击标签时，携带文件路径
- [x] 发出tab_close_requested信号当点击标签关闭按钮时，携带文件路径
- [x] 标签样式与现有UI风格协调
- [x] 标签正确显示文件名（从路径提取）
- [x] 支持标签拖放重排（setMovable(True)）
- [x] 发出tab_moved信号当标签被拖动时
- [x] 拖放后file_path_map正确更新
- [x] 拖动时有视觉反馈效果

## TabbedPanelTitleBar验证
- [x] TabbedPanelTitleBar类成功创建在components/tabbed_panel_title_bar.py
- [x] 正确组合PanelTitleBar和DocumentTabBar
- [x] 标题栏布局美观，标签栏位置合适
- [x] 提供connect_data_manager方法连接DataManager
- [x] 正确监听DataManager的file_opened信号并添加标签
- [x] 正确监听DataManager的file_closed信号并移除标签
- [x] 正确监听DataManager的file_switched信号并切换当前标签
- [x] 用户点击标签时调用DataManager.switch_to_file()
- [x] 用户点击关闭按钮时调用DataManager.close_file()
- [x] 保持与PanelTitleBar相同的外观风格

## TextView集成验证
- [x] TextView中添加了connect_data_manager方法
- [x] 正确监听DataManager的data_loaded信号
- [x] 信号触发时正确从DataManager获取current_book_model
- [x] 正确调用set_book_model更新显示
- [x] 没有打开文件时正确显示placeholder页面
- [x] 保持原有的set_book_model方法正常工作
- [x] 保持原有的show_placeholder和show_content方法正常工作
- [x] TextView的其他原有功能不受影响

## DataManager保存功能验证
- [x] DataManager的save_current_data()能正确保存到.readhis文件
- [x] 保存时使用当前活动文档的数据
- [x] 切换标签后保存，能正确保存当前活动文档
- [x] data_saved信号在保存成功后正确发出
- [x] 关闭标签时DataManager能正确清理资源
- [x] 关闭当前标签时能正确切换到其他标签

## 组件导出验证
- [x] components/__init__.py中导出了DocumentTabBar
- [x] components/__init__.py中导出了TabbedPanelTitleBar
- [x] 能够从components模块正确导入所有新组件
- [x] 原有导出的组件保持不变

## 低耦合验证
- [x] DocumentTabBar不直接依赖DataManager
- [x] TabbedPanelTitleBar通过信号-槽与DataManager通信
- [x] TextView通过信号-槽与DataManager通信
- [x] 组件间无直接引用依赖（除了必要的信号连接）
- [x] 代码架构符合分层设计原则
- [x] DataManager的核心逻辑未被修改

## 集成测试验证
- [x] 语法检查通过，所有Python文件无语法错误
- [x] 端到端测试：打开文件能在标签栏显示
- [x] 应用程序成功启动并运行
- [x] 多个文件可以成功加载
- [ ] 端到端测试：切换标签能正确更新TextView显示
- [ ] 端到端测试：关闭标签能正确从管理器移除
- [ ] 端到端测试：保存功能正常工作
- [ ] 整体用户体验流畅
- [x] 无明显的性能问题
- [x] 无崩溃或异常
