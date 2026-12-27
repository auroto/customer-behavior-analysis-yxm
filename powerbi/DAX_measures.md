# Power BI 看板设计方案与 DAX 度量值

> **已生成的交付物**：
> - `measures.dax`：6 个核心度量值 + 1 个辅助度量值，可直接复制粘贴到 Power BI Desktop；
> - `customer_behavior_dashboard/customer_behavior_dashboard.pbip`：已建好的 PBIP 看板项目（含数据模型、7 个度量值与 16 个视觉对象），Power BI Desktop 打开后另存为 `.pbix` 即可；
> - `dashboard_preview.png`：用真实数据渲染的一页看板预览图；
> - `看板搭建操作步骤.md`：若 PBIP 打开异常，按此文档手动搭建，约 20 分钟。

## 数据源
- 首选：PostgreSQL `localhost:5432` → 数据库 `customer_behavior` → 表 `customer`
- 备选（直连报错时）：导入 `data/customer_cleaned.csv`
- 单表事实模型，无日期字段 → **不画时间趋势折线图**

## 新建度量值（在"数据"窗格右键 `customer` 表 → 新建度量值）

```dax
Total Revenue = SUM(customer[purchase_amount])

Avg Purchase = AVERAGE(customer[purchase_amount])

Customer Count = DISTINCTCOUNT(customer[customer_id])

Avg Review Rating = AVERAGE(customer[review_rating])

Discount Rate =
DIVIDE(
    CALCULATE(COUNTROWS(customer), customer[discount_applied] = "Yes"),
    COUNTROWS(customer)
)

Loyal Customer % =
DIVIDE(
    CALCULATE(COUNTROWS(customer), customer[previous_purchases] > 10),
    COUNTROWS(customer)
)
```

## 一页看板版式

| 区域 | 视觉对象 | 对应分析 |
|---|---|---|
| 顶部 KPI 行 | 5 张卡片：总收入、平均客单价、顾客数、平均评分、折扣率 | 全局概览 |
| 中部左 | 按 `category` 的收入柱状图（补充分析）；按 `age_group` 的收入柱状图 | 补充分析、Q10 |
| 中部中 | `item_purchased` 的商品 Top 10（按 `Order Count` 前 10 筛选） | 补充分析 |
| 中部右 | `subscription_status` 平均消费对比；`discount_applied` 平均评分对比 | Q5、Q11 |
| 右下 | `category` × `discount_applied` 订单量矩阵（自定义改造） | 补充分析 |
| 侧边切片器 | `season`、`category`、`gender`、`discount_applied`、`subscription_status` | 筛选联动 |
| 可选 | `location` 填充地图 | 地域分布 |

## 交付物
- `powerbi/customer_behavior_dashboard.pbix`
- `powerbi/dashboard_preview.png`（导出图片，README 中引用，便于无 Power BI 的读者查看）
