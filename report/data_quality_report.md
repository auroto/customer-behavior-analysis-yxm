# 数据质量校验报告

> 由 `python -m src.run` 自动生成 · 2026-12-28 05:49 UTC

## 1. 清洗前（原始 CSV）

| 检查项 | 结果 | 说明 |
|---|---|---|
| 原始行数 = 3900 | PASS | 实际 3900 行 |
| 原始列数 = 18 | PASS | 实际 18 列 |
| 评分缺失数 = 37 | PASS | 实际 37 个 |
| 折扣列与优惠码列逐行一致 | PASS | 可按同品类中位数填充并删除冗余列 |

## 2. 清洗后（入库前断言）

| 检查项 | 结果 | 说明 |
|---|---|---|
| 列集合与顺序 = 19 列标准表 | PASS | 实际 19 列 |
| 行数 = 3900 | PASS | 实际 3900 行 |
| customer_id 唯一且非空 | PASS | 重复 0 个 |
| 全表缺失值 = 0 | PASS | 实际 0 个 |
| purchase_amount ∈ [20, 100] | PASS | 实际 [20, 100] |
| review_rating ∈ [2.5, 5.0] | PASS | 实际 [2.5, 5.0] |
| category 为 4 个预期品类 | PASS | Accessories, Clothing, Footwear, Outerwear |
| age_group 为 4 个等频分箱 | PASS | Adult, Middle-aged, Senior, Young Adult |
| purchase_frequency_days 映射完整 | PASS | [7, 14, 30, 90, 365] |
| 冗余列 promo_code_used 已删除 | PASS | 仅保留 discount_applied |
| 核心口径与报告一致 | PASS | 总营收 233081 / 均消 59.76 / 均分 3.75 |

## 3. 星型维度表

| 维度表 | 行数 | 主键 |
|---|---:|---|
| `dim_product` | 25 | `item_purchased` |
| `dim_category` | 4 | `category` |
| `dim_age_group` | 4 | `age_group` |
