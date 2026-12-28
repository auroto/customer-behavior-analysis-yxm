-- ============================================================
-- 索引与执行计划对照实验（临时表，不修改正式表）
-- 用法：在 pgAdmin 的同一个 Query Tool 窗口一次性执行整个文件（临时表只在同一会话有效），
--       把 EXPLAIN ANALYZE 的 Planning Time / Execution Time / Scan 类型填入
--       report/sql_performance.md
-- 说明：3,900 行属于小表，顺序扫描未必比索引扫描慢；是否建索引应以
--       EXPLAIN ANALYZE 实测为准，而不是凭直觉。
-- ============================================================

-- 1. 构造无索引副本并做基线查询
DROP TABLE IF EXISTS customer_noidx;
CREATE TEMP TABLE customer_noidx AS SELECT * FROM customer;

EXPLAIN (ANALYZE, BUFFERS)
SELECT category, COUNT(*) AS orders, ROUND(SUM(purchase_amount), 2) AS revenue
FROM customer_noidx
WHERE category = 'Clothing'
GROUP BY category;

-- 2. 在 category 上建索引并重新 ANALYZE
CREATE INDEX idx_noidx_category ON customer_noidx (category);
ANALYZE customer_noidx;

EXPLAIN (ANALYZE, BUFFERS)
SELECT category, COUNT(*) AS orders, ROUND(SUM(purchase_amount), 2) AS revenue
FROM customer_noidx
WHERE category = 'Clothing'
GROUP BY category;

-- 3. 复合索引对「品类 + 折扣 + 金额」筛选的效果
CREATE INDEX idx_noidx_cat_disc_amt ON customer_noidx (category, discount_applied, purchase_amount);
ANALYZE customer_noidx;

EXPLAIN (ANALYZE, BUFFERS)
SELECT item_purchased, AVG(purchase_amount) AS avg_spend
FROM customer_noidx
WHERE category = 'Clothing' AND discount_applied = 'Yes'
GROUP BY item_purchased;
