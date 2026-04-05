# 文档标签页切换功能 - 实现计划

## [ ] Task 1: 创建DocumentTabBar标签栏组件
- **Priority**: P0
- **Depends On**: None
- **Description**:
  - 创建独立的DocumentTabBar组件，继承自QTabBar
  - 支持添加标签、移除标签、切换标签
  - 提供Qt信号：tab_clicked, tab_close_requested
  - 标签显示文档标题（从文件路径提取文件名）
  - 支持标签关闭按钮
- **Acceptance Criteria Addressed**: AC-1
- **Test Requirements**:
  - `programmatic` TR-1.1: 能够正确添加标签
  - `programmatic` TR-1.2: 能够正确移除标签
  - `programmatic` TR-1.3: 点击标签时发出tab_clicked信号，携带文件路径
  - `programmatic` TR-1.4: 点击关闭按钮时发出tab_close_requested信号，携带文件路径
  - `human-judgement` TR-1.5: 标签样式与现有UI风格协调
- **Notes**: 放置在components目录下，命名为document_tab_bar.py

## [ ] Task 2: 创建TabbedPanelTitleBar带标签的标题栏
- **Priority**: P0
- **Depends On**: Task 1
- **Description**:
  - 创建TabbedPanelTitleBar组件，继承自QWidget
  - 内部组合PanelTitleBar和DocumentTabBar
  - 提供connect_data_manager方法连接DataManager
  - 监听DataManager的信号：file_opened, file_closed, file_switched
  - 响应用户标签操作，调用DataManager的switch_to_file()和close_file()
  - 保持与PanelTitleBar相同的外观风格
- **Acceptance Criteria Addressed**: AC-2, AC-3
- **Test Requirements**:
  - `human-judgement` TR-2.1: 标题栏布局美观，标签栏位置合适
  - `programmatic` TR-2.2: 能够正确响应DataManager的信号更新标签
  - `programmatic` TR-2.3: 用户点击标签时调用DataManager.switch_to_file()
  - `programmatic` TR-2.4: 用户点击关闭按钮时调用DataManager.close_file()
- **Notes**: 放置在components目录下，命名为tabbed_panel_title_bar.py

## [ ] Task 3: 修改TextView以支持DataManager
- **Priority**: P0
- **Depends On**: None
- **Description**:
  - 在TextView中添加connect_data_manager方法
  - 监听DataManager的data_loaded信号
  - 收到信号时从DataManager获取current_book_model并调用set_book_model更新显示
  - 当没有打开文件时显示placeholder页面
  - 保持TextView原有的所有功能不变
- **Acceptance Criteria Addressed**: AC-4
- **Test Requirements**:
  - `programmatic` TR-3.1: 监听data_loaded信号
  - `programmatic` TR-3.2: 信号触发时正确从DataManager获取book_model并更新显示
  - `programmatic` TR-3.3: 没有打开文件时正确显示placeholder
  - `programmatic` TR-3.4: 保持原有set_book_model等方法正常工作
- **Notes**: 只添加新功能，不修改现有核心逻辑

## [ ] Task 4: 验证DataManager保存功能
- **Priority**: P0
- **Depends On**: None
- **Description**:
  - 验证DataManager的save_current_data()功能正常工作
  - 确保保存时使用当前活动文档的数据
  - 确保标签切换不影响保存功能
  - 确保关闭标签前能正确提示保存（可选，本次迭代可不实现）
- **Acceptance Criteria Addressed**: AC-5
- **Test Requirements**:
  - `programmatic` TR-4.1: 调用save_current_data()能正确保存到.readhis文件
  - `programmatic` TR-4.2: 切换标签后保存，能正确保存当前活动文档
  - `programmatic` TR-4.3: data_saved信号正确发出
- **Notes**: 主要是验证现有功能，如有需要修复bug

## [ ] Task 5: 更新components/__init__.py导出新组件
- **Priority**: P1
- **Depends On**: Task 1, Task 2
- **Description**:
  - 在components/__init__.py中添加新组件的导出
  - 包括DocumentTabBar、TabbedPanelTitleBar
- **Acceptance Criteria Addressed**: AC-6
- **Test Requirements**:
  - `programmatic` TR-5.1: 能够从components模块正确导入新组件
- **Notes**: 保持现有导出不变

## [ ] Task 6: 集成测试和验证
- **Priority**: P1
- **Depends On**: Task 1, Task 2, Task 3, Task 4, Task 5
- **Description**:
  - 编写简单测试脚本验证整体功能
  - 验证组件间信号通信正常
  - 验证标签切换时文档正确显示
  - 验证保存功能正常
- **Acceptance Criteria Addressed**: AC-1, AC-2, AC-3, AC-4, AC-5, AC-6
- **Test Requirements**:
  - `programmatic` TR-6.1: 端到端测试通过
  - `human-judgement` TR-6.2: 整体用户体验流畅
  - `human-judgement` TR-6.3: 代码依赖关系符合低耦合要求
  - `programmatic` TR-6.4: 保存功能测试通过
- **Notes**: 测试实际使用场景
