-- ============================================================
-- 零售顾客消费行为分析 · PostgreSQL 业务查询
-- 数据来源：customer_behavior.customer（见 sql/00_data_dictionary.md）
-- 说明：Q1-Q10 对应原项目 10 道业务题；Q5 修正了原 SQL 的排序写法；
--       Q8b 为 DENSE_RANK 并列排名改造版；Q11-Q12 为自编题。
-- ============================================================

-- 0. 先验：确认行数与总收入口径
SELECT COUNT(*) AS row_count,
       ROUND(SUM(purchase_amount), 2) AS total_revenue,
       ROUND(AVG(purchase_amount), 2) AS avg_purchase
FROM customer;

-- Q1. 男性与女性顾客分别贡献了多少收入？
SELECT gender,
       SUM(purchase_amount) AS revenue
FROM customer
GROUP BY gender;

-- Q2. 哪些顾客使用了折扣，但消费仍高于平均客单价？
SELECT customer_id, purchase_amount
FROM customer
WHERE discount_applied = 'Yes'
  AND purchase_amount >= (SELECT AVG(purchase_amount) FROM customer);

-- Q3. 平均评分最高的 5 个商品是什么？
-- 注：review_rating::numeric 是 PostgreSQL 类型转换语法
SELECT item_purchased,
       ROUND(AVG(review_rating::numeric), 2) AS "Average Product Rating"
FROM customer
GROUP BY item_purchased
ORDER BY AVG(review_rating) DESC
LIMIT 5;

-- Q4. Standard 与 Express 配送的平均消费金额对比
SELECT shipping_type,
       ROUND(AVG(purchase_amount), 2) AS avg_purchase
FROM customer
WHERE shipping_type IN ('Standard', 'Express')
GROUP BY shipping_type;

-- Q5. 订阅与非订阅顾客的平均消费与总收入对比
-- 改造点：原项目 ORDER BY total_revenue, avg_spend DESC 只对 avg_spend 降序，
--         这里改为两者均降序，更符合"谁花得更多"的问题。
SELECT subscription_status,
       COUNT(customer_id) AS total_customers,
       ROUND(AVG(purchase_amount), 2) AS avg_spend,
       ROUND(SUM(purchase_amount), 2) AS total_revenue
FROM customer
GROUP BY subscription_status
ORDER BY total_revenue DESC, avg_spend DESC;

-- Q6. 折扣使用占比最高的 5 个商品
SELECT item_purchased,
       ROUND(100.0 * SUM(CASE WHEN discount_applied = 'Yes' THEN 1 ELSE 0 END) / COUNT(*), 2) AS discount_rate
FROM customer
GROUP BY item_purchased
ORDER BY discount_rate DESC
LIMIT 5;

-- Q7. 按历史购买次数将顾客分为 New / Returning / Loyal，并统计人数
WITH customer_type AS (
    SELECT customer_id,
           previous_purchases,
           CASE
               WHEN previous_purchases = 1 THEN 'New'
               WHEN previous_purchases BETWEEN 2 AND 10 THEN 'Returning'
               ELSE 'Loyal'
           END AS customer_segment
    FROM customer
)
SELECT customer_segment,
       COUNT(*) AS "Number of Customers"
FROM customer_type
GROUP BY customer_segment;

-- Q8. 每个品类中购买量 Top 3 的商品（窗口函数：分组排名）
WITH item_counts AS (
    SELECT category,
           item_purchased,
           COUNT(customer_id) AS total_orders,
           ROW_NUMBER() OVER (
               PARTITION BY category
               ORDER BY COUNT(customer_id) DESC
           ) AS item_rank
    FROM customer
    GROUP BY category, item_purchased
)
SELECT item_rank, category, item_purchased, total_orders
FROM item_counts
WHERE item_rank <= 3;

-- Q8b. 自编改造：改用 DENSE_RANK 处理并列名次，对比 ROW_NUMBER 的差异
WITH item_counts AS (
    SELECT category,
           item_purchased,
           COUNT(customer_id) AS total_orders,
           DENSE_RANK() OVER (
               PARTITION BY category
               ORDER BY COUNT(customer_id) DESC
           ) AS dense_rank
    FROM customer
    GROUP BY category, item_purchased
)
SELECT dense_rank, category, item_purchased, total_orders
FROM item_counts
WHERE dense_rank <= 3
ORDER BY category, dense_rank;

-- Q9. 历史复购者（previous_purchases > 5）是否更倾向订阅？
SELECT subscription_status,
       COUNT(customer_id) AS repeat_buyers
FROM customer
WHERE previous_purchases > 5
GROUP BY subscription_status;

-- Q10. 各年龄段的收入贡献
SELECT age_group,
       SUM(purchase_amount) AS total_revenue
FROM customer
GROUP BY age_group
ORDER BY total_revenue DESC;

-- ============================================================
-- 自编业务题（区别于原项目，面试可讲"我补充了什么"）
-- ============================================================

-- Q11. 折扣与非折扣客户的平均客单价、平均评分对比
SELECT discount_applied,
       COUNT(*) AS orders,
       ROUND(AVG(purchase_amount), 2) AS avg_spend,
       ROUND(AVG(review_rating), 2)   AS avg_rating
FROM customer
GROUP BY discount_applied;

-- Q12. 忠诚客户（previous_purchases > 10）中订阅者的收入贡献
SELECT subscription_status,
       COUNT(*) AS customers,
       ROUND(SUM(purchase_amount), 2) AS revenue,
       ROUND(AVG(purchase_amount), 2) AS avg_spend
FROM customer
WHERE previous_purchases > 10
GROUP BY subscription_status;
