# PyQTTitleBar - Product Requirement Document

## Overview

* **Summary**: 一个类似VSCode或Obsidian的文本编辑器标题栏，支持多标签页管理、拖拽排序、关闭按钮和活动状态指示。

* **Purpose**: 提供一个现代化、功能完整的标题栏组件，用于PyQt应用程序中的多文档管理。

* **Target Users**: PyQt应用程序开发者，特别是需要实现多文档界面的文本编辑器、IDE等应用。

## Goals

* 实现类似VSCode/Obsidian风格的标题栏，支持多标签页

* 提供标签页的拖拽排序功能

* 支持标签页的关闭操作

* 显示活动标签页的状态指示

* 提供简洁美观的视觉效果

## Non-Goals (Out of Scope)

* 实现完整的文本编辑器功能

* 集成文件系统操作

* 实现主题切换功能

* 支持标签页的固定功能

## Background & Context

* 现代IDE和文本编辑器普遍采用多标签页的标题栏设计

* PyQt提供了基础组件，但需要自定义实现标签页的拖拽和排序功能

* 本项目将作为一个独立的组件库，可被其他PyQt应用程序集成

## Functional Requirements

* **FR-1**: 支持多标签页显示，每个标签页包含文件名和关闭按钮

* **FR-2**: 支持标签页的拖拽排序功能

* **FR-3**: 支持点击标签页切换活动文档

* **FR-4**: 支持通过关闭按钮关闭标签页

* **FR-5**: 显示活动标签页的视觉指示

## Non-Functional Requirements

* **NFR-1**: 响应式设计，标签页宽度随内容自适应

* **NFR-2**: 流畅的拖拽动画效果

* **NFR-3**: 符合现代UI设计风格，简洁美观

* **NFR-4**: 良好的代码结构和可维护性

## Constraints

* **Technical**: 使用PyQt5框架实现

* **Dependencies**: 仅依赖PyQt5标准库

## Assumptions

* 应用程序将在Windows、MacOS和Linux平台上运行

* 标题栏将作为独立组件集成到主应用程序中

## Acceptance Criteria

### AC-1: 多标签页显示

* **Given**: 标题栏初始化并添加多个标签页

* **When**: 应用程序启动

* **Then**: 标题栏显示所有添加的标签页，每个标签页包含文件名和关闭按钮

* **Verification**: `human-judgment`

### AC-2: 标签页拖拽排序

* **Given**: 标题栏中有多个标签页

* **When**: 用户拖拽标签页到新位置

* **Then**: 标签页移动到新位置，其他标签页自动调整位置

* **Verification**: `human-judgment`

### AC-3: 标签页切换

* **Given**: 标题栏中有多个标签页

* **When**: 用户点击非活动标签页

* **Then**: 被点击的标签页成为活动状态，显示视觉指示

* **Verification**: `human-judgment`

### AC-4: 标签页关闭

* **Given**: 标题栏中有多个标签页

* **When**: 用户点击标签页的关闭按钮

* **Then**: 标签页被从标题栏中移除

* **Verification**: `human-judgment`

### AC-5: 活动状态指示

* **Given**: 标题栏中有多个标签页

* **When**: 标签页状态变为活动

* **Then**: 活动标签页显示明显的视觉指示（如不同背景色）

* **Verification**: `human-judgment`

## Open Questions

* [x] 是否需要支持标签页的右键菜单？

* [x] 是否需要支持标签页的固定功能？

* [x] 是否需要支持标签页的悬停效果？

