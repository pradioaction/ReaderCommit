# 窗口管理方案 - 实现计划

## [ ] Task 1: 修改ReaderTitleBar的鼠标事件处理逻辑
- **Priority**: P0
- **Depends On**: None
- **Description**: 
  - 修改ReaderTitleBar的mousePressEvent、mouseMoveEvent和mouseDoubleClickEvent方法
  - 确保拖动标题栏时移动主窗口而不是内部窗口
  - 保持双击标题栏最大化/恢复窗口的功能
- **Acceptance Criteria Addressed**: AC-1, AC-3
- **Test Requirements**:
  - `human-judgment` TR-1.1: 拖动标题栏时主窗口应跟随鼠标移动
  - `human-judgment` TR-1.2: 双击标题栏时窗口应在最大化和恢复状态之间切换
  - `human-judgment` TR-1.3: 其他窗口功能（如大小调整）应正常工作
- **Notes**: 需要确保正确获取主窗口对象，避免移动内部窗口

## [ ] Task 2: 测试窗口移动功能
- **Priority**: P1
- **Depends On**: Task 1
- **Description**: 
  - 启动应用程序
  - 拖动标题栏测试主窗口移动功能
  - 检查内部窗口布局是否保持一致
  - 测试与其他窗口功能的兼容性
- **Acceptance Criteria Addressed**: AC-1, AC-2, AC-3
- **Test Requirements**:
  - `human-judgment` TR-2.1: 拖动标题栏时主窗口应平滑移动
  - `human-judgment` TR-2.2: 移动后内部窗口布局应保持不变
  - `human-judgment` TR-2.3: 其他窗口功能应正常工作
- **Notes**: 测试时应确保窗口移动操作无卡顿，内部窗口布局无异常

## [ ] Task 3: 优化窗口移动的平滑性
- **Priority**: P2
- **Depends On**: Task 2
- **Description**: 
  - 优化鼠标事件处理逻辑，提高窗口移动的平滑性
  - 确保窗口移动操作的响应时间小于50ms
- **Acceptance Criteria Addressed**: AC-1
- **Test Requirements**:
  - `human-judgment` TR-3.1: 窗口移动操作应平滑，无卡顿
  - `human-judgment` TR-3.2: 窗口移动操作的响应时间应小于50ms
- **Notes**: 可以通过减少事件处理的复杂度和优化计算逻辑来提高性能
