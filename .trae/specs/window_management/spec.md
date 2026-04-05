# 窗口管理方案 - 产品需求文档

## Overview
- **Summary**: 设计并实现一套完整的窗口管理方案，确保拖动自定义标题栏时能够正确移动主窗口，同时保持窗口层级关系和用户操作流程的连贯性。
- **Purpose**: 解决当前拖动标题栏仅移动内部窗口而不移动主窗口的问题，提供符合用户预期的窗口操作体验。
- **Target Users**: 使用该应用程序的所有用户。

## Goals
- 实现拖动自定义标题栏时移动主窗口
- 保持窗口层级关系的正确性
- 维持用户操作流程的连贯性
- 确保窗口移动的平滑性和响应性

## Non-Goals (Out of Scope)
- 修改窗口的其他功能（如大小调整、最大化/最小化等）
- 改变窗口的视觉样式
- 添加新的窗口操作功能

## Background & Context
- 当前应用程序使用自定义的 `ReaderTitleBar` 组件作为窗口标题栏
- 主窗口使用 `Qt.FramelessWindowHint` 移除了系统边框
- 目前拖动 `ReaderTitleBar` 时只移动了标题栏本身，而不是主窗口
- 应用程序包含多个内部窗口（如 DocumentsView、LibrariesView、TextView）

## Functional Requirements
- **FR-1**: 拖动自定义标题栏时，主窗口应跟随鼠标移动
- **FR-2**: 窗口移动操作应保持平滑和响应性
- **FR-3**: 窗口移动后，内部窗口的布局应保持不变
- **FR-4**: 窗口移动操作应不影响其他窗口功能（如大小调整、最大化/最小化等）

## Non-Functional Requirements
- **NFR-1**: 窗口移动操作的响应时间应小于 50ms
- **NFR-2**: 窗口移动过程中应保持视觉上的连贯性
- **NFR-3**: 实现应兼容现有的窗口管理功能

## Constraints
- **Technical**: 使用 PyQt5 框架实现
- **Dependencies**: 依赖现有的 `ReaderTitleBar` 组件和 `MainWindow` 类

## Assumptions
- 应用程序运行在支持 PyQt5 的环境中
- 用户使用鼠标进行窗口操作
- 主窗口是应用程序的顶级窗口

## Acceptance Criteria

### AC-1: 拖动标题栏移动主窗口
- **Given**: 应用程序已启动，主窗口可见
- **When**: 用户在自定义标题栏上按下鼠标左键并拖动
- **Then**: 主窗口应跟随鼠标移动，内部窗口布局保持不变
- **Verification**: `human-judgment`
- **Notes**: 移动操作应平滑，无卡顿

### AC-2: 窗口移动后的布局一致性
- **Given**: 主窗口已通过拖动标题栏移动
- **When**: 检查内部窗口的布局
- **Then**: 内部窗口的布局应与移动前保持一致
- **Verification**: `human-judgment`
- **Notes**: 内部窗口的大小和相对位置应保持不变

### AC-3: 与其他窗口功能的兼容性
- **Given**: 主窗口已通过拖动标题栏移动
- **When**: 尝试使用其他窗口功能（如大小调整、最大化/最小化等）
- **Then**: 这些功能应正常工作
- **Verification**: `human-judgment`
- **Notes**: 窗口移动操作不应影响其他窗口功能

## Open Questions
- [ ] 无

## Technical Implementation Details

### 标题栏与主窗口通信机制
- **父对象引用**：`ReaderTitleBar` 组件在创建时，主窗口作为父对象传递给构造函数：`self.title_bar = ReaderTitleBar(self)`
- **获取主窗口**：在 `ReaderTitleBar` 的鼠标事件处理方法中，通过 `self.parent()` 方法获取主窗口对象：`self.window = self.parent()`
- **直接方法调用**：通过获取的主窗口对象，直接调用其方法来实现窗口操作：
  - 移动窗口：`self.window.move(new_x, new_y)`
  - 最大化/恢复窗口：`self.window.showMaximized()` 或 `self.window.showNormal()`
- **事件传递**：鼠标事件在 `ReaderTitleBar` 中处理，然后通过上述机制将操作传递给主窗口

### 窗口移动实现原理
1. **记录初始位置**：在 `mousePressEvent` 中，记录鼠标按下时的全局位置：`self.drag_start_pos = event.globalPos()`
2. **计算移动距离**：在 `mouseMoveEvent` 中，计算鼠标当前位置与初始位置的差值：`delta = event.globalPos() - self.drag_start_pos`
3. **更新窗口位置**：根据计算出的距离，更新主窗口的位置：`self.window.move(self.window.x() + delta.x(), self.window.y() + delta.y())`
4. **更新初始位置**：在每次移动后，更新初始位置，以便下次计算：`self.drag_start_pos = event.globalPos()`
