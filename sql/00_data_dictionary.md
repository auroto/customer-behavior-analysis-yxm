# 数据字典与口径说明

数据来源：原项目 `customer_shopping_behavior.csv`（3900 行 × 18 列），清洗后 `data/customer_cleaned.csv`（3900 行 × 19 列），导入 PostgreSQL 表 `customer_behavior.customer`。

## 字段清单（清洗后 19 列）

| 字段 | 中文含义 | 类型/取值 | 说明 |
|---|---|---|---|
| `customer_id` | 顾客编号 | 1–3900 整数 | 每行一笔记录，编号唯一，**不可当唯一客户数以外的去重依据** |
| `age` | 年龄 | 18–70 | 均值 44.07 |
| `gender` | 性别 | Male / Female | Male 2652，Female 1248 |
| `item_purchased` | 购买商品 | 25 种 | 如 Blouse、Sneakers、Gloves |
| `category` | 品类 | 4 类 | Clothing / Accessories / Footwear / Outerwear |
| `purchase_amount` | 购买金额（USD） | 20–100 整数 | 原字段名 `Purchase Amount (USD)`，均值 **59.76**；全表总收入 **233,081** |
| `location` | 所在州 | 50 个美国州 | 可做地图视觉 |
| `size` | 尺码 | S / M / L / XL | |
| `color` | 颜色 | 25 种 | |
| `season` | 季节 | Spring / Summer / Fall / Winter | 无真实日期 |
| `review_rating` | 商品评分 | 2.5–5.0 | 原 37 个缺失已按**同品类中位数**填充，均值 **3.75** |
| `subscription_status` | 是否订阅 | Yes / No | Yes 1053，No 2847 |
| `shipping_type` | 配送方式 | 6 种 | Standard / Express / Free Shipping 等 |
| `discount_applied` | 是否使用折扣 | Yes / No | Yes 1677，No 2223 |
| `previous_purchases` | 历史购买次数 | 1–50 | **数据集之外的历史累计次数**，均值 25.35；不是本表内的复购次数 |
| `payment_method` | 支付方式 | 6 种 | PayPal / Credit Card / Venmo / Cash 等 |
| `frequency_of_purchases` | 购买频率 | 7 种 | Weekly / Fortnightly / Monthly 等 |
| `age_group` | 年龄段（新增） | Young Adult / Adult / Middle-aged / Senior | `pd.qcut(age, q=4)` 四分位等频分箱，每段约 975 人 |
| `purchase_frequency_days` | 购买间隔天数（新增） | 7 / 14 / 30 / 90 / 365 | 由 `frequency_of_purchases` 映射得到 |

已删除字段：`promo_code_used`（与 `discount_applied` 逐行完全一致，属于冗余列，验证 `(df['discount_applied'] == df['promo_code_used']).all()` 返回 True）。

## 关键口径提醒（面试常被追问）

1. 一行 = 一笔购买记录，`customer_id` 1–3900 无重复，因此 `COUNT(*)` 与 `COUNT(customer_id)` 在本表等价。
2. 无真实日期/时间字段 → **不能做时间序列、留存率、同比环比**；只能做分群、结构、对比分析。
3. `previous_purchases` 是历史购买次数，Q7 的 New/Returning/Loyal 分群口径是 `=1` / `2–10` / `>10`（沿用原项目定义），Segment 人数分别为 **83 / 701 / 3116**。
4. 缺失值用"同品类中位数"而不是全局中位数：不同品类评分基准不同，按品类填充更少扭曲分布。
5. 无渠道/成本/毛利字段 → 折扣分析只能看"客单价与评分"，**不能下结论说折扣提升利润**。

## 星型维度表（由 `src/clean.py::build_dimensions` 从清洗表派生，随 `python -m src.run` 输出）

| 表 | 主键 | 字段 | 粒度 |
|---|---|---|---|
| `dim_product.csv` | `item_purchased` | `category`, `avg_item_rating`, `item_discount_rate`, `item_orders`, `item_revenue` | 一行 = 一个商品（25 行） |
| `dim_category.csv` | `category` | `category_revenue`, `category_orders`, `category_avg_rating`, `category_revenue_share` | 一行 = 一个品类（4 行） |
| `dim_age_group.csv` | `age_group` | `age_min`, `age_max`, `group_size` | 一行 = 一个年龄段（4 行） |

关系（Power BI 与 SQL JOIN 共用同一口径）：`customer.item_purchased → dim_product.item_purchased`、`customer.category → dim_category.category`、`customer.age_group → dim_age_group.age_group`，均为多对一、单向；维度主键唯一，不会产生扇形扩展导致收入重复计算。
