# Book View 实现计划 - 模型扁平化映射 + 委托视觉聚合

## 核心设计哲学
- **存储层 (Model Internal)**：保持数据结构的完整性，以 Pair (一对) 为最小单元存储，方便业务逻辑管理
- **视图层 (View External)**：将每一对数据拆解为两个独立的行（Row），使 QModelIndex 能精确定位到"左"或"右"，从而实现独立选择、独立编辑
- **表现层 (Delegate)**：通过自定义绘制，在视觉上把相邻的两行"框"在一起，营造出"这是一对数据"的错觉，同时保留内部的分割线

## 任务分解

### [x] 任务 1: 重构 BookModel 类
- **Priority**: P0
- **Depends On**: None
- **Description**:
  - 继承 QAbstractTableModel
  - 实现"一拆二"映射逻辑
  - 重写 rowCount()、columnCount()、data()、setData() 等方法
  - 添加 addPair() 方法
- **Success Criteria**:
  - 模型能够正确处理句子和注解的成对存储
  - 行数计算为实际对数 * 2
  - 数据映射正确，能根据行号奇偶性返回对应的数据
- **Test Requirements**:
  - `programmatic` TR-1.1: 模型能够正确返回行数（实际对数 * 2）
  - `programmatic` TR-1.2: 数据映射正确，奇数行返回注解，偶数行返回句子
  - `human-judgement` TR-1.3: 代码结构清晰，注释完善

### [x] 任务 2: 创建 BookDelegate 类
- **Priority**: P0
- **Depends On**: 任务 1
- **Description**:
  - 继承 QStyledItemDelegate
  - 实现"视觉聚合"逻辑
  - 重写 sizeHint() 方法，返回固定的较小高度
  - 重写 paint() 方法，实现边框绘制和文本对齐
- **Success Criteria**:
  - 委托能够正确绘制相邻的两行，使其看起来像一个整体
  - 中间有分割线
  - 支持独立选择效果
- **Test Requirements**:
  - `programmatic` TR-2.1: sizeHint() 返回固定高度（约30px）
  - `human-judgement` TR-2.2: 相邻两行有统一的外框和中间分割线
  - `human-judgement` TR-2.3: 支持独立选择效果

### [x] 任务 3: 创建 BookView 类
- **Priority**: P0
- **Depends On**: 任务 1, 任务 2
- **Description**:
  - 创建新的 BookView 类，使用 QTableView
  - 配置视图，实现"去表格化"
  - 隐藏表头和网格
  - 设置列宽和行高
  - 配置选择模式
- **Success Criteria**:
  - 视图能够正确显示模型数据
  - 视觉效果符合设计要求
  - 支持独立选择
- **Test Requirements**:
  - `programmatic` TR-3.1: 视图能够正确显示模型数据
  - `human-judgement` TR-3.2: 视图看起来像自定义列表，没有表格线
  - `human-judgement` TR-3.3: 支持独立选择效果

### [x] 任务 4: 集成到主应用
- **Priority**: P1
- **Depends On**: 任务 1, 任务 2, 任务 3
- **Description**:
  - 修改 TextView 类，使用新的 BookView
  - 测试整体功能
- **Success Criteria**:
  - 应用能够正常运行
  - 界面显示正确
  - 功能符合要求
- **Test Requirements**:
  - `programmatic` TR-4.1: 应用能够正常启动
  - `human-judgement` TR-4.2: 界面显示正确，符合设计要求
  - `human-judgement` TR-4.3: 功能正常，支持独立选择和编辑

## 技术实现要点

### 模型实现要点
- **rowCount()**: 返回 实际对数 * 2
- **data()**:
  - 利用 index.row() % 2 判断当前请求的是左数据 (0) 还是 右数据 (1)
  - 利用 index.row() // 2 定位到内部存储的第几对
  - 增加自定义角色 (如 Qt::UserRole+1) 返回 side (0/1)，供 Delegate 绘制时使用
- **setData()**: 根据行号奇偶性，分别更新内部结构体的 left 或 right 字段
- **addPair()**: 插入时需 beginInsertRows(..., start*2, start*2+1)，一次性插入两行

### 委托实现要点
- **sizeHint()**: 返回固定的较小高度（例如 30px）
- **paint()**:
  - 调用基类绘制：先调用 QStyle::drawControl(CE_ItemViewItem) 处理背景选中态、悬停态
  - 绘制文本：根据 side 决定文本对齐方式
  - 绘制边框：
    - 仅在 偶数行 (Side 0) 执行绘制逻辑
    - 计算一个高度为 单行高 * 2 的矩形 pairRect
    - 绘制圆角外框包裹这两行
    - 在中间绘制分割线

### 视图实现要点
- 隐藏表头：horizontalHeader()->setVisible(false), verticalHeader()->setVisible(false)
- 隐藏网格：setShowGrid(false)
- 列宽设置：设置为 Stretch 填满窗口
- 行高设置：verticalHeader()->setDefaultSectionSize() 需与 Delegate 的 sizeHint 一致
- 选择模式：SelectItems，允许用户只选中半块区域