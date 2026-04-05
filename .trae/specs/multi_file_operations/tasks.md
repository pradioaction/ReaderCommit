# 多文件操作功能 - 实现计划

## [ ] Task 1: 扩展DataManager支持多文件管理
- **Priority**: P0
- **Depends On**: None
- **Description**:
  - 重构DataManager以支持管理多个文件
  - 添加文件存储字典：file_path -> (book_item, book_model)
  - 添加当前活动文件跟踪
  - 实现file_opened、file_closed、file_switched信号
  - 保持向后兼容性
- **Acceptance Criteria Addressed**: AC-1, AC-2, AC-3
- **Test Requirements**:
  - `programmatic` TR-1.1: 能够同时存储多个文件
  - `programmatic` TR-1.2: 能够切换当前文件
  - `programmatic` TR-1.3: 发出正确的信号
  - `programmatic` TR-1.4: 向后兼容性保持
- **Notes**: 保持现有API不变

## [ ] Task 2: 实现配置系统
- **Priority**: P0
- **Depends On**: None
- **Description**:
  - 创建ConfigManager类
  - 实现最大文件数量限制（默认10）
  - 实现文件类型白名单（json, txt, md, readhis）
  - 实现文件大小限制（默认10MB）
  - 实现配置验证
  - 添加get_config和set_config方法
- **Acceptance Criteria Addressed**: AC-4, AC-5, AC-6
- **Test Requirements**:
  - `programmatic` TR-2.1: 配置能正确读取和设置
  - `programmatic` TR-2.2: 配置验证工作
  - `programmatic` TR-2.3: 默认值正确
- **Notes**: 配置可以从文件或内存读取

## [ ] Task 3: 实现错误处理和日志系统
- **Priority**: P0
- **Depends On**: Task 2
- **Description**:
  - 创建FileError类继承Exception
  - 实现文件大小检查
  - 实现文件格式验证
  - 实现错误日志记录
  - 实现文件访问冲突检测
- **Acceptance Criteria Addressed**: AC-4, AC-5
- **Test Requirements**:
  - `programmatic` TR-3.1: 文件大小检查工作
  - `programmatic` TR-3.2: 格式验证工作
  - `programmatic` TR-3.3: 错误被正确记录
- **Notes**: 使用Python logging模块

## [ ] Task 4: 实现TextView标签页UI
- **Priority**: P0
- **Depends On**: Task 1
- **Description**:
  - 在TextView中添加QTabWidget
  - 标签页位于标题栏下方
  - 实现标签页点击切换
  - 实现标签页关闭按钮
  - 标签页显示文件名
  - 样式与整体UI一致
- **Acceptance Criteria Addressed**: AC-2, AC-3, AC-8
- **Test Requirements**:
  - `human-judgement` TR-4.1: 标签页显示正确
  - `programmatic` TR-4.2: 切换功能正常
  - `programmatic` TR-4.3: 关闭功能正常
  - `human-judgement` TR-4.4: 样式一致美观
- **Notes**: 使用QTabWidget的setTabsClosable

## [ ] Task 5: 实现多文件选择对话框
- **Priority**: P1
- **Depends On**: Task 1, Task 2
- **Description**:
  - 修改FileTree支持多文件选择
  - 或在标题栏"打开"菜单中添加"打开多个文件"
  - 实现批量文件加载
  - 连接到DataManager
- **Acceptance Criteria Addressed**: AC-1
- **Test Requirements**:
  - `programmatic` TR-5.1: 能选择多个文件
  - `programmatic` TR-5.2: 批量加载工作
- **Notes**: 使用QFileDialog.getOpenFileNames

## [ ] Task 6: 实现进度追踪
- **Priority**: P1
- **Depends On**: Task 1
- **Description**:
  - 添加loading_progress信号
  - 显示单个文件加载进度
  - 显示整体加载进度
  - 可以在状态栏或对话框显示
- **Acceptance Criteria Addressed**: AC-7
- **Test Requirements**:
  - `human-judgement` TR-6.1: 进度能正确显示
  - `programmatic` TR-6.2: 信号正确发出
- **Notes**: 保持简单，不用太复杂

## [ ] Task 7: 集成所有功能到MainWindow
- **Priority**: P0
- **Depends On**: Task 1, Task 2, Task 4, Task 5
- **Description**:
  - 连接DataManager信号到TextView
  - 连接标签页切换信号
  - 连接标签页关闭信号
  - 集成多文件选择
  - 集成配置系统
- **Acceptance Criteria Addressed**: All
- **Test Requirements**:
  - `programmatic` TR-7.1: 所有功能集成
  - `human-judgement` TR-7.2: UI正常工作
- **Notes**: 进行全面集成测试

## [ ] Task 8: 测试和优化
- **Priority**: P1
- **Depends On**: Task 7
- **Description**:
  - 测试多文件打开
  - 测试标签页切换
  - 测试标签页关闭
  - 测试错误处理
  - 性能测试和优化
- **Acceptance Criteria Addressed**: All
- **Test Requirements**:
  - `programmatic` TR-8.1: 所有功能正常
  - `human-judgement` TR-8.2: 用户体验良好
- **Notes**: 进行完整的端到端测试
