# Power BI 看板设计：星型模型、DAX 度量值与两页交互

> **已生成的交付物**：
> - `measures.dax`：10 条 DAX 度量值（分 3 个显示文件夹），可直接复制粘贴；
> - `customer_behavior_dashboard/customer_behavior_dashboard.pbip`：主版 PBIP 项目（5 张表 + 3 条关系 + 2 页 + 20 个视觉对象），用 Power BI Desktop 打开后按 F5 刷新即可；
> - `dashboard_preview.png`：一页看板预览图（由 Desktop 导出的 PDF 渲染）；
> - `看板搭建操作步骤.md`：若 PBIP 打开异常，按此文档手动搭建兜底。

## 1. 数据模型（星型模型）

事实表 `customer`（3,900 行，一行一笔购买）通过 3 条**多对一、单向**关系连接维度表：

| 表 | 行数 | 主键/连接键 | 角色 |
|---|---:|---|---|
| `customer` | 3,900 | `customer_id`（主键），`item_purchased` / `category` / `age_group`（外键） | 事实表 |
| `dim_product` | 25 | `item_purchased` | 商品维度：品类、平均评分、折扣率、订单量、收入 |
| `dim_category` | 4 | `category` | 品类维度：收入、订单量、收入占比、平均评分 |
| `dim_age_group` | 4 | `age_group` | 年龄段维度：最小/最大年龄、组内人数 |
| `TopNSelector` | 5 | `TopNLabel` | What-if 参数表：Top 5 / 10 / 15 / 20 / 25 |

关系方向：`customer[item_purchased] → dim_product[item_purchased]`、`customer[category] → dim_category[category]`、`customer[age_group] → dim_age_group[age_group]`（均由 `SemanticModel/definition/relationships.tmdl` 定义）。
数据源路径通过参数 `DataFolder`（`definition/expressions.tmdl`）统一管理，换机器只改这一处。无日期字段，**不画时间趋势折线图**。

## 2. 度量值（共 10 条，按显示文件夹分组）

| 显示文件夹 | 度量值 | 公式/口径 |
|---|---|---|
| 01 基础度量 | `Total Revenue` | `SUM(customer[purchase_amount])` → $233,081 |
| 01 基础度量 | `Avg Purchase` | `AVERAGE(customer[purchase_amount])` → $59.76 |
| 01 基础度量 | `Customer Count` | `DISTINCTCOUNT(customer[customer_id])` → 3,900 |
| 01 基础度量 | `Avg Review Rating` | `AVERAGE(customer[review_rating])` → 3.75 |
| 01 基础度量 | `Order Count` | `COUNTROWS(customer)`，供 TopN 排名与明细表使用 |
| 02 比率度量 | `Discount Rate` | `DIVIDE(CALCULATE(COUNTROWS(customer), discount_applied="Yes"), COUNTROWS(customer))` → 43.0% |
| 02 比率度量 | `Loyal Customer %` | `DIVIDE(CALCULATE(COUNTROWS(customer), previous_purchases>10), COUNTROWS(customer))` → 79.9% |
| 03 动态 Top N | `Item Rank` | `RANKX(ALL(dim_product[item_purchased]), [Order Count], , DESC, Dense)` |
| 03 动态 Top N | `TopN Value` | `VALUE(SUBSTITUTE(SELECTEDVALUE(TopNSelector[TopNLabel], "Top 10"), "Top ", ""))` |
| 03 动态 Top N | `TopN Flag` | `IF([Item Rank] <= [TopN Value], 1, 0)` |

> 动态 Top N 原理：切片器把 `TopNSelector[TopNLabel]` 的选择传给 `[TopN Value]`，`[Item Rank]` 在 `ALL(dim_product[item_purchased])` 上按订单量降序做 `Dense` 排名，`[TopN Flag] = 1` 作为图表视觉级筛选器。未选择时 `SELECTEDVALUE` 回退到 `"Top 10"`。并列（Dense）时可能略多于 N 个商品，这是有意保留的并列口径。

## 3. 页面结构

### 第 1 页 · 顾客消费行为总览（16 个视觉对象，1280 × 720）
| 区域 | 视觉对象 | 对应分析 |
|---|---|---|
| 顶部 KPI 行 | 5 张卡片：总收入、平均客单价、顾客数、平均评分、折扣率 | 全局概览 |
| 左侧切片器 | `season`、`category`、`gender`、`discount_applied`、`subscription_status` | 全页联动 |
| 中部 | 品类收入、年龄段收入（Q10）、订阅 vs 非订阅平均消费（Q5） | 结构与对比 |
| 底部 | 商品订单量 Top 10（静态筛选）、折扣评分对比（Q11）、品类 × 折扣矩阵 | 补充分析 |

### 第 2 页 · 商品明细（动态 Top N）（4 个视觉对象）
| 视觉对象 | 类型 | 配置 |
|---|---|---|
| Top N 切片器 | slicer（`TopNSelector[TopNLabel]`） | 5 个磁贴：Top 5 / 10 / 15 / 20 / 25，驱动本页动态筛选 |
| 商品订单量 Top N | clusteredBarChart | 轴 `dim_product[item_purchased]`，值 `[Order Count]`，按 `[Order Count]` 降序，视觉级筛选 `[TopN Flag] = 1` |
| 商品明细与排名 | tableEx | `dim_product` 的 4 列 + `[Order Count]` + `[Item Rank]`，按 `[Order Count]` 降序 |
| 品类筛选器 | slicer（`dim_product[category]`） | 对明细表和商品图做交叉筛选 |

## 4. 校验口径
- 选 `category = Clothing`：总营收应为 **$104,264**；选 `discount_applied = Yes`：平均评分约 **3.74**（Q11）。
- 第 2 页 TopN 默认 Top 10 时，Blouse（171 单）排第 1，且与 Pants、Jewelry 并列 `[Item Rank] = 1`；切到 Top 5 后商品数应随之减少。
