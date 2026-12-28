-- ============================================================
-- 进阶 SQL：维表 JOIN · 窗口函数族 · 累计占比 · NTILE · EXISTS · 视图
-- 前置：先运行 python -m src.run --load 写入 customer + dim_product +
--       dim_category + dim_age_group（见 src/load.py）
-- 每题注释标明考察点，便于面试逐题讲解。
-- ============================================================

-- Q13 [考察点：INNER JOIN 事实表 × 维度表 + 多列 GROUP BY + 口径对账]
-- 用 dim_category 维度表与事实表按品类对账，验证维度表收入占比与事实一致。
SELECT f.category,
       COUNT(*) AS orders,
       ROUND(SUM(f.purchase_amount), 2) AS fact_revenue,
       d.category_revenue AS dim_revenue,
       d.category_revenue_share
FROM customer f
JOIN dim_category d ON d.category = f.category
GROUP BY f.category, d.category_revenue, d.category_revenue_share
ORDER BY fact_revenue DESC;

-- Q14 [考察点：ROW_NUMBER / RANK / DENSE_RANK 并列排名差异 + 维表 JOIN]
-- 按订单量排序（存在并列），三种排名函数并排展示：RANK 并列后跳号，DENSE_RANK 不跳号。
WITH item_rev AS (
    SELECT p.item_purchased,
           p.category,
           SUM(f.purchase_amount) AS item_revenue,
           COUNT(*) AS orders
    FROM customer f
    JOIN dim_product p ON p.item_purchased = f.item_purchased
    GROUP BY p.item_purchased, p.category
)
SELECT item_purchased,
       category,
       item_revenue,
       orders,
       ROW_NUMBER() OVER (ORDER BY orders DESC) AS rn,
       RANK()       OVER (ORDER BY orders DESC) AS rk,
       DENSE_RANK() OVER (ORDER BY orders DESC) AS dr
FROM item_rev
ORDER BY orders DESC, item_revenue DESC;

-- Q15 [考察点：SUM() OVER (PARTITION BY ... ORDER BY ... ROWS ...) 累计占比 / 帕累托]
-- 在每个品类内部按商品收入降序算累计收入占比，定位贡献前 80% 的核心单品。
WITH item_rev AS (
    SELECT category,
           item_purchased,
           SUM(purchase_amount) AS item_revenue
    FROM customer
    GROUP BY category, item_purchased
),
cum AS (
    SELECT category,
           item_purchased,
           item_revenue,
           SUM(item_revenue) OVER (
               PARTITION BY category
               ORDER BY item_revenue DESC
               ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW
           ) AS cum_revenue,
           SUM(item_revenue) OVER (PARTITION BY category) AS cat_revenue
    FROM item_rev
)
SELECT category,
       item_purchased,
       item_revenue,
       ROUND(100.0 * cum_revenue / cat_revenue, 2) AS cum_share_pct
FROM cum
ORDER BY category, cum_share_pct;

-- Q16 [考察点：NTILE(4) 分箱 + HAVING 分组后过滤 + 维度表 JOIN]
-- 按年龄段维度表统计客单价，用 NTILE 分成四档，并过滤样本量 >= 500 的组。
SELECT a.age_group,
       a.age_min,
       a.age_max,
       COUNT(*) AS orders,
       ROUND(AVG(f.purchase_amount)::numeric, 2) AS avg_spend,
       NTILE(4) OVER (ORDER BY AVG(f.purchase_amount)) AS spend_quartile
FROM customer f
JOIN dim_age_group a ON a.age_group = f.age_group
GROUP BY a.age_group, a.age_min, a.age_max
HAVING COUNT(*) >= 500
ORDER BY avg_spend DESC;

-- Q17 [考察点：相关子查询 + EXISTS 半连接 + 维表自比]
-- 找出「同品类内平均评分高于品类平均」且「至少出现过一次折扣购买」的商品。
SELECT p.item_purchased,
       p.category,
       p.avg_item_rating,
       p.item_discount_rate
FROM dim_product p
WHERE p.avg_item_rating > (
          SELECT AVG(p2.avg_item_rating)
          FROM dim_product p2
          WHERE p2.category = p.category
      )
  AND EXISTS (
          SELECT 1
          FROM customer f
          WHERE f.item_purchased = p.item_purchased
            AND f.discount_applied = 'Yes'
      )
ORDER BY p.category, p.avg_item_rating DESC;

-- Q18 [考察点：CREATE OR REPLACE VIEW + 多层 CTE + CASE 标记聚合]
-- 建立「品类 × 年龄段 × 订阅状态」汇总视图，供 Power BI 或后续分析直接复用。
CREATE OR REPLACE VIEW v_category_customer_summary AS
WITH base AS (
    SELECT category,
           age_group,
           subscription_status,
           purchase_amount,
           CASE WHEN previous_purchases > 10 THEN 1 ELSE 0 END AS is_loyal
    FROM customer
)
SELECT category,
       age_group,
       subscription_status,
       COUNT(*) AS orders,
       ROUND(SUM(purchase_amount), 2) AS revenue,
       ROUND(100.0 * AVG(is_loyal), 2) AS loyal_pct
FROM base
GROUP BY category, age_group, subscription_status;

SELECT * FROM v_category_customer_summary
ORDER BY revenue DESC
LIMIT 10;
