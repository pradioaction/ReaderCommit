# UI增强功能二期 - 实现计划

## [ ] Task 1: 优化空白界面配色方案
- **Priority**: P0
- **Depends On**: None
- **Description**:
  - 修改TextView、LibrariesView、DocumentsView的空白界面配色
  - 与内容页面形成清晰的视觉区分
  - 保持整体设计一致性
- **Acceptance Criteria Addressed**: AC-1
- **Test Requirements**:
  - `human-judgement` TR-1.1: 空白界面配色差异明显
  - `human-judgement` TR-1.2: 整体设计保持一致
- **Notes**: 使用更柔和的背景色或微妙的装饰元素

## [ ] Task 2: 实现文库界面空白状态提示
- **Priority**: P0
- **Depends On**: None
- **Description**:
  - 在LibrariesPanel中添加空白状态提示
  - 提示文字："暂未添加书签"
  - 样式与整体UI保持一致
  - 添加书签后自动隐藏提示
- **Acceptance Criteria Addressed**: AC-2
- **Test Requirements**:
  - `human-judgement` TR-2.1: 无书签时显示提示
  - `human-judgement` TR-2.2: 提示样式与整体UI一致
  - `programmatic` TR-2.3: 添加书签后提示消失
- **Notes**: 使用QStackedWidget实现切换

## [ ] Task 3: 扩展DataManager支持多文件
- **Priority**: P0
- **Depends On**: None
- **Description**:
  - 扩展DataManager以支持管理多个打开的文件
  - 添加文件切换功能
  - 添加file_opened、file_closed、file_switched信号
  - 保持向后兼容性
- **Acceptance Criteria Addressed**: AC-4, AC-5, AC-6
- **Test Requirements**:
  - `programmatic` TR-3.1: 能够同时管理多个文件
  - `programmatic` TR-3.2: 能够在文件间切换
  - `programmatic` TR-3.3: 发出正确的信号
- **Notes**: 每个文件需要独立的BookItem和BookModel

## [ ] Task 4: 实现TextView标签页UI
- **Priority**: P0
- **Depends On**: Task 3
- **Description**:
  - 在TextView标题栏下方添加QTabWidget
  - 设计标签页视觉样式
  - 实现标签页点击切换功能
  - 支持关闭标签页
- **Acceptance Criteria Addressed**: AC-3, AC-4, AC-5, AC-6, AC-7
- **Test Requirements**:
  - `human-judgement` TR-4.1: 标签页布局合理
  - `programmatic` TR-4.2: 点击标签页正确切换内容
  - `programmatic` TR-4.3: 支持关闭标签页
  - `human-judgement` TR-4.4: 响应式适配良好
- **Notes**: 标签页位于标题栏下方

## [ ] Task 5: 集成所有功能并测试
- **Priority**: P0
- **Depends On**: Task 1, Task 2, Task 4
- **Description**:
  - 集成所有功能到MainWindow
  - 连接信号和槽
  - 测试空白界面配色
  - 测试文库空白状态提示
  - 测试标签页功能
  - 验证响应式适配
- **Acceptance Criteria Addressed**: All
- **Test Requirements**:
  - `programmatic` TR-5.1: 所有功能正常工作
  - `human-judgement` TR-5.2: UI响应式，在不同窗口尺寸下正常显示
  - `human-judgement` TR-5.3: 整体设计一致美观
- **Notes**: 进行全面测试
