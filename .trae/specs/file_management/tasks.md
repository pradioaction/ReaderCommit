# 文件管理系统 - 实现计划

## \[x] Task 1: 设计和实现文件管理器组件

- **Priority**: P0
- **Depends On**: None
- **Description**:
  - 创建文件管理器组件，用于显示文件夹结构和文件列表
  - 支持显示json、txt、md、readhis等文本格式文件
  - 实现文件格式的动态添加机制
- **Acceptance Criteria Addressed**: AC-1
- **Test Requirements**:
  - `programmatic` TR-1.1: 文件管理器能够正确显示指定文件夹中的文件
  - `programmatic` TR-1.2: 文件管理器能够识别和显示json、txt、md、readhis格式的文件
  - `human-judgment` TR-1.3: 文件管理器界面简洁直观，操作流畅
- **Notes**: 需要使用PyQt的文件系统模型或自定义组件来实现

## \[x] Task 2: 实现UUID生成功能

- **Priority**: P0
- **Depends On**: None
- **Description**:
  - 使用当前时间精确到毫秒生成UUID
  - 确保UUID的唯一性
- **Acceptance Criteria Addressed**: AC-3
- **Test Requirements**:
  - `programmatic` TR-2.1: 生成的UUID包含时间戳信息
  - `programmatic` TR-2.2: 多次生成的UUID不同
- **Notes**: 可以使用time模块获取当前时间，结合其他信息生成UUID

## \[x] Task 3: 设计和实现数据管理层

- **Priority**: P0
- **Depends On**: Task 2
- **Description**:
  - 在BookItem和BookModel之上设计一层数据管理层
  - 实现BookItem和BookModel的生成和销毁管理
  - 实现数据的注入和获取功能
  - 设计支持较大文件阅读的架构
- **Acceptance Criteria Addressed**: AC-5, AC-8
- **Test Requirements**:
  - `programmatic` TR-3.1: 数据管理层能够正确创建和销毁BookItem和BookModel
  - `programmatic` TR-3.2: 数据管理层能够正确注入和获取数据
  - `human-judgment` TR-3.3: 加载接近10MB的文件时运行流畅
- **Notes**: 需要考虑内存管理和性能优化，避免一次性加载全部数据

## \[x] Task 4: 实现文本处理功能

- **Priority**: P0
- **Depends On**: Task 3
- **Description**:
  - 实现文本的分段功能，按照换行符分割
  - 实现文本的分句功能，按照常见中英文句末符号分割
  - 将处理后的数据加载到BookItem中
- **Acceptance Criteria Addressed**: AC-4
- **Test Requirements**:
  - `programmatic` TR-4.1: 能够正确按照换行符分段
  - `programmatic` TR-4.2: 能够正确按照句末符号分句
  - `programmatic` TR-4.3: 处理后的数据能够正确加载到BookItem中
- **Notes**: 需要考虑各种句末符号的情况，如句号、问号、感叹号等

## \[x] Task 5: 实现文件加载功能

- **Priority**: P0
- **Depends On**: Task 1, Task 4
- **Description**:
  - 实现文件双击加载功能
  - 在同级目录中查找同名的readhis文件
  - 实现基于UUID的重复判断逻辑
  - 根据判断结果决定是否加载readhis文件
- **Acceptance Criteria Addressed**: AC-2
- **Test Requirements**:
  - `programmatic` TR-5.1: 双击文件后能够正确加载文件内容
  - `programmatic` TR-5.2: 能够正确查找并加载同名的readhis文件
  - `programmatic` TR-5.3: 能够根据UUID判断文件是否重复
- **Notes**: 需要处理文件路径的构建和文件存在性检查

## \[x] Task 6: 实现保存功能
- **Priority**: P0
- **Depends On**: Task 5
- **Description**:
  - 在标题栏中的编辑菜单实现保存按钮功能
  - 实现快捷键保存功能
  - 实现数据更新到BookItem的逻辑
  - 实现保存BookItem和书签数据到readhis文件的功能
- **Acceptance Criteria Addressed**: AC-7
- **Test Requirements**:
  - `programmatic` TR-6.1: 点击保存按钮能够正确保存数据
  - `programmatic` TR-6.2: 使用快捷键能够正确保存数据
  - `programmatic` TR-6.3: 数据能够正确更新到BookItem
  - `programmatic` TR-6.4: 数据能够正确保存到readhis文件
- **Notes**: 需要处理文件路径的构建和文件写入操作

## \[ ] Task 7: 实现书签功能

- **Priority**: P1
- **Depends On**: Task 6
- **Description**:
  - 实现LibrariesView中存储用户标记的内容和位置
  - 实现点击书签跳转到指定位置的功能
- **Acceptance Criteria Addressed**: AC-6
- **Test Requirements**:
  - `programmatic` TR-7.1: 能够在LibrariesView中存储书签数据
  - `human-judgment` TR-7.2: 点击书签能够正确跳转到指定位置
- **Notes**: 需要使用BookModel的send\_text\_with\_coordinates方法来获取书签位置

## \[ ] Task 8: 测试和优化

- **Priority**: P1
- **Depends On**: All previous tasks
- **Description**:
  - 测试所有功能的正确性
  - 优化大文件加载和显示的性能
  - 修复可能存在的bug
  - 完善错误处理机制
- **Acceptance Criteria Addressed**: All
- **Test Requirements**:
  - `programmatic` TR-8.1: 所有功能能够正常工作
  - `human-judgment` TR-8.2: 大文件加载和显示流畅
  - `human-judgment` TR-8.3: 界面操作流畅，无明显卡顿
- **Notes**: 需要进行全面的测试，包括边界情况和异常处理

