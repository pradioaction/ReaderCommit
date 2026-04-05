# 文件管理系统 - 产品需求文档

## Overview
- **Summary**: 实现一个文件管理系统，支持显示和加载多种文本格式文件，包括json、txt、md和自定义的readhis格式，同时提供书签功能和保存机制。
- **Purpose**: 解决用户在阅读和编辑文本文件时的文件管理、加载、保存和书签管理问题。
- **Target Users**: 需要阅读和编辑文本文件的用户，特别是需要管理多个文件和书签的用户。

## Goals
- 实现资源管理器，显示打开的文件夹和多种文本格式文件
- 支持双击加载文件，并自动查找同名的readhis文件
- 使用精确到毫秒的时间生成UUID
- 实现文本的分段和分句功能
- 设计一层控制BookItem和BookModel的生成、销毁和数据管理
- 实现书签功能，支持在库中点击书签跳转到指定位置
- 实现保存功能，支持快捷键保存
- 设计支持较大文件(小于10MB)阅读的软件架构

## Non-Goals (Out of Scope)
- 不支持非文本格式文件的显示和编辑
- 不支持网络文件的直接加载
- 不支持文件版本控制
- 不支持多用户协作编辑

## Background & Context
- 现有的BookItem和BookModel类已经实现了基本的数据结构和模型功能
- 需要在现有基础上添加文件管理、加载和保存功能
- 需要设计一个更成熟的软件架构来支持较大文件的阅读

## Functional Requirements
- **FR-1**: 资源管理器显示功能
  - 能够显示打开的文件夹
  - 能够显示json、txt、md、readhis等多种文本格式文件
  - 支持动态添加新的文件格式

- **FR-2**: 文件加载功能
  - 双击文件后加载文件内容
  - 在同级文件中寻找同名的readhis文件
  - 如果存在readhis文件，根据其中存储的UUID判断是否重复
  - 根据判断结果决定是否加载readhis文件

- **FR-3**: UUID生成功能
  - 使用当前时间精确到毫秒制作UUID

- **FR-4**: 文本处理功能
  - 加载文本后，按照换行符进行分段
  - 按照常见中英文表示一句话的符号进行分句
  - 将处理后的数据加载到模型中

- **FR-5**: 数据管理层设计
  - 在BookItem和BookModel之上设计一层控制它们的生成、销毁
  - 负责数据的注入和获取

- **FR-6**: 书签功能
  - LibrariesView存储用户标记的内容和位置
  - 在库中点击书签跳转到指定位置

- **FR-7**: 保存功能
  - 支持在编辑中点击保存按钮保存
  - 支持使用常用快捷键保存
  - 保存后将数据更新到BookItem
  - 同时保存BookItem和书签数据到同名的readhis文件

## Non-Functional Requirements
- **NFR-1**: 性能要求
  - 支持小于10MB的文件阅读
  - 加载和保存操作响应时间不超过2秒
  - 界面操作流畅，无明显卡顿

- **NFR-2**: 可扩展性
  - 支持动态添加新的文件格式
  - 软件架构易于扩展和维护

- **NFR-3**: 用户体验
  - 界面简洁直观
  - 操作流程符合用户习惯
  - 提供清晰的反馈信息

## Constraints
- **Technical**: 使用PyQt5框架，Python语言
- **Business**: 保持与现有代码的兼容性
- **Dependencies**: 依赖现有的BookItem和BookModel类

## Assumptions
- 用户主要处理文本文件，不涉及二进制文件
- 文件大小不超过10MB
- 用户熟悉基本的文件操作和快捷键

## Acceptance Criteria

### AC-1: 资源管理器显示
- **Given**: 用户打开应用程序
- **When**: 用户在资源管理器中浏览文件夹
- **Then**: 资源管理器显示打开的文件夹和其中的json、txt、md、readhis文件
- **Verification**: `human-judgment`

### AC-2: 文件加载
- **Given**: 资源管理器中显示了文件列表
- **When**: 用户双击一个文件
- **Then**: 应用程序加载文件内容，并查找同名的readhis文件
- **Verification**: `programmatic`

### AC-3: UUID生成
- **Given**: 应用程序需要生成UUID
- **When**: 加载新文件或创建新内容
- **Then**: 应用程序使用当前时间精确到毫秒生成UUID
- **Verification**: `programmatic`

### AC-4: 文本处理
- **Given**: 应用程序加载了文本文件
- **When**: 应用程序处理文本内容
- **Then**: 文本按照换行符分段，按照句末符号分句
- **Verification**: `programmatic`

### AC-5: 数据管理
- **Given**: 应用程序运行中
- **When**: 需要创建、销毁或管理BookItem和BookModel
- **Then**: 数据管理层正确处理这些操作
- **Verification**: `programmatic`

### AC-6: 书签功能
- **Given**: 用户在LibrariesView中添加了书签
- **When**: 用户点击书签
- **Then**: 视图跳转到书签指定的位置
- **Verification**: `human-judgment`

### AC-7: 保存功能
- **Given**: 用户编辑了文件内容
- **When**: 用户点击保存按钮或使用快捷键
- **Then**: 应用程序保存数据到BookItem和同名的readhis文件
- **Verification**: `programmatic`

### AC-8: 大文件支持
- **Given**: 用户加载一个接近10MB的文本文件
- **When**: 用户浏览和编辑文件内容
- **Then**: 应用程序运行流畅，无明显卡顿
- **Verification**: `human-judgment`

## Open Questions
- [ ] 如何处理文件编码问题，确保正确读取和保存不同编码的文件
- [ ] 如何优化大文件的加载和显示，避免内存占用过高
- [ ] 如何实现书签的持久化存储和管理
- [ ] 如何处理文件系统的权限问题
- [ ] 如何实现文件的自动保存功能