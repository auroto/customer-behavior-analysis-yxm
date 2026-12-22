# Power BI 看板设计方案与 DAX 度量值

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
| 中部左 | 按 `category` 的收入柱状图；按 `age_group` 的收入柱状图 | Q10、品类结构 |
| 中部中 | `item_purchased` 的商品 Top 10（按记录数或收入） | Q8 |
| 中部右 | `subscription_status` 平均消费对比；`discount_applied` 平均评分对比 | Q5、Q11 |
| 右下 | `discount_applied` × `category` 交叉矩阵（自定义改造） | Q6 |
| 侧边切片器 | `season`、`category`、`gender`、`discount_applied`、`subscription_status` | 筛选联动 |
| 可选 | `location` 填充地图 | 地域分布 |

## 交付物
- `powerbi/customer_behavior_dashboard.pbix`
- `powerbi/dashboard_preview.png`（导出图片，README 中引用，便于无 Power BI 的读者查看）
