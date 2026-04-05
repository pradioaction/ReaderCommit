# 文档标签页切换功能 - 产品需求文档

## 概述
- **Summary**: 在TextView标题栏实现低耦合的标签页切换文档功能，直接使用现有的DataManager管理文档状态，允许用户同时打开多个文档并通过标签页快速切换。
- **Purpose**: 提升用户多文档编辑体验，复用已有的DataManager功能，保持代码架构的清晰和低耦合性。
- **Target Users**: QSDReader的终端用户，需要同时编辑多个文档的用户。

## 目标
- 实现独立的文档标签栏组件
- 直接使用现有的DataManager管理打开的文档状态
- 在标题栏集成标签栏功能
- 通过信号-槽机制实现组件间解耦通信
- 保持TextView保持简洁，只负责显示单个文档
- 确保保存功能正常工作

## 非目标
- 不实现标签页拖拽排序功能（本次迭代）
- 不实现标签页右键菜单（本次迭代）
- 不修改TextView的核心显示逻辑
- 不修改DataManager的核心逻辑
- 不破坏现有架构的分层设计

## 背景与上下文
- 当前架构采用MVC + 分层设计，已有清晰的职责分离
- TextView目前只能显示单个文档
- PanelTitleBar目前只有标题和折叠按钮
- **重要发现：DataManager已完整实现多文档管理功能**，包括：
  - open_files字典存储所有打开的文档
  - switch_to_file()切换文档
  - close_file()关闭文档
  - save_current_data()保存当前文档
  - 完整的Qt信号：file_opened, file_closed, file_switched, data_loaded, data_saved等
- 需要在保持低耦合的前提下扩展功能

## 功能需求
- **FR-1**: 创建DocumentTabBar组件，负责显示和切换文档标签
- **FR-2**: 直接使用DataManager管理文档，无需创建新的管理器类
- **FR-3**: 创建TabbedPanelTitleBar组件，在原PanelTitleBar基础上集成标签栏
- **FR-4**: 通过Qt信号-槽机制实现标签切换文档
- **FR-5**: 支持添加、关闭、切换文档标签
- **FR-6**: 确保DataManager的save_current_data()功能正常工作

## 非功能需求
- **NFR-1**: 组件间通过信号-槽通信，无直接依赖
- **NFR-2**: 直接复用DataManager，避免代码重复
- **NFR-3**: 保持现有代码风格一致
- **NFR-4**: 标签栏UI美观，与现有风格协调

## 约束
- **Technical**: PyQt5框架，必须遵循现有架构
- **Business**: 保持低耦合设计原则，复用DataManager
- **Dependencies**: 依赖现有的BookModel、PanelTitleBar和DataManager

## 假设
- DataManager已经正确实现并在应用中使用
- 每个打开的文档对应一个BookModel实例，由DataManager管理
- 标签页显示文档标题为文件名称（从路径提取）
- 用户通过标签切换时，TextView显示对应文档内容
- DataManager的save_current_data()能正确保存当前活动文档

## 验收标准

### AC-1: DocumentTabBar组件实现
- **Given**: 应用程序启动
- **When**: 创建DocumentTabBar实例
- **Then**: 组件能够显示多个标签，支持切换，发出切换信号
- **Verification**: `programmatic`

### AC-2: 使用DataManager管理文档
- **Given**: DataManager实例存在
- **When**: 添加、移除、切换文档
- **Then**: DataManager能正确跟踪文档列表和当前文档，发出相应信号
- **Verification**: `programmatic`

### AC-3: TabbedPanelTitleBar集成标签栏
- **Given**: TabbedPanelTitleBar实例创建
- **When**: 与DataManager连接
- **Then**: 标题栏能正确显示标签并响应用户操作
- **Verification**: `human-judgment`

### AC-4: TextView与DataManager集成
- **Given**: TextView与DataManager连接
- **When**: 用户切换标签
- **Then**: TextView能正确显示对应文档内容
- **Verification**: `programmatic`

### AC-5: 保存功能正常工作
- **Given**: 用户编辑了文档内容
- **When**: 调用DataManager.save_current_data()
- **Then**: 当前活动文档的数据被正确保存到.readhis文件
- **Verification**: `programmatic`

### AC-6: 组件间低耦合
- **Given**: 所有组件实现完成
- **When**: 检查代码依赖关系
- **Then**: 组件间通过信号-槽通信，无直接依赖
- **Verification**: `human-judgment`

## 开放问题
- [ ] 标签页关闭按钮的位置和样式
- [ ] 标签页标题过长时的处理策略
