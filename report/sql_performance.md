# SQL 性能验证记录（EXPLAIN ANALYZE）

> 本文件记录索引与执行计划对照实验的**复现方法和结果填写位**。
> 由于 PostgreSQL 采用 `scram-sha-256` 认证，自动化环境未持有本机数据库密码，
> 因此下表耗时留空，**不填推测值**；请在 pgAdmin 中按 `sql/03_index_and_explain.sql` 实跑后填入并截图。

## 复现步骤

1. 设置密码并运行 `python -m src.run --load`，写入 `customer` 及 3 张维度表，并自动创建主键与索引（`src/load.py` 的 `DDL_STATEMENTS`）。
2. 在 pgAdmin 的**同一个 Query Tool 窗口**里一次性执行整个 `sql/03_index_and_explain.sql`（`TEMP TABLE` 只在同一会话内有效）。
3. 把每段 `EXPLAIN (ANALYZE, BUFFERS)` 输出的扫描方式、Planning Time、Execution Time、Buffers 填入下表。
4. 截图命名见 `report/sql_screenshots/README.md` 的 `P1_explain_baseline.png`、`P2_explain_category_index.png`、`P3_explain_composite_index.png`。

## 结果记录表

| 实验 | 索引状态 | Scan 类型 | Planning Time | Execution Time | Buffers |
|---|---|---|---|---|---|
| 1 · 基线 | 无索引（`customer_noidx`） | 待实测 | 待实测 | 待实测 | 待实测 |
| 2 · 单列索引 | `idx_noidx_category` | 待实测 | 待实测 | 待实测 | 待实测 |
| 3 · 复合索引 | `idx_noidx_cat_disc_amt` | 待实测 | 待实测 | 待实测 | 待实测 |

## 面试讲解要点

- **为什么要用临时表做对照**：正式表 `customer` 已由 `load.py` 建好主键和索引，用 `CREATE TEMP TABLE ... AS SELECT * FROM customer` 复制一份无索引副本，可以在同一批 3,900 行数据上公平对比。
- **小表上索引不一定更快**：3,900 行数据顺序扫描（`Seq Scan`）通常只需几毫秒，索引扫描还要额外回表；是否建索引要看 `EXPLAIN ANALYZE` 的实测结果，而不是"建了索引就一定优化"。
- **真正适合建索引的场景**：`customer_id` 主键（唯一性与点查）、`category`/`item_purchased`/`age_group` 等高频分组筛选字段；若数据量扩大到几十万行，复合索引 `(category, discount_applied, purchase_amount)` 对多条件过滤更有价值。
- **与 SQL 题目的呼应**：`sql/02_advanced_sql.sql` 的 Q13–Q18 全部基于事实表 + 维度表 JOIN，演示了窗口函数族、累计占比、分箱、半连接与视图。
