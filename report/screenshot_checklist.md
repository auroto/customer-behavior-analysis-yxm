# 截图清单（改造后需补拍 / 重拍）

> 目的：让简历里写的每一项技术能力都有可核查的截图证据。
> 已有截图（`report/sql_screenshots/` 的 13 张 Q0~Q12）继续有效；下面按优先级列出**新增或需要更新**的截图。

## A. SQL 进阶题（放在 `report/sql_screenshots/`）

在 pgAdmin 的 `customer_behavior` 库 Query Tool 中运行 `sql/02_advanced_sql.sql`，逐题截取「SQL + 结果集」：

| 文件名 | 对应查询 | 截图里应能看到什么 |
|---|---|---|
| `Q13_category_reconciliation.png` | Q13 维表 JOIN 对账 | 4 行：Clothing 104,264 / Accessories 74,200 / Footwear 36,093 / Outerwear 18,524，`fact_revenue = dim_revenue` |
| `Q14_rank_functions.png` | Q14 三种排名函数对比 | 25 行，前 3 行订单量均为 171（Blouse/Pants/Jewelry），`rk` 均为 1、`dr` 均为 1，第 4 行 `rk=4` 而 `dr=2` |
| `Q15_cumulative_share.png` | Q15 品类内累计收入占比 | 每个品类第一行 `cum_share_pct` 最小、逐行递增至接近 100 |
| `Q16_age_ntile.png` | Q16 NTILE 分箱 + HAVING | 4 个年龄段，`avg_spend` 约 59~61，`spend_quartile` 1~4 |
| `Q17_rating_above_category.png` | Q17 相关子查询 + EXISTS | 约 11 行，Gloves / Hat / Handbag 等评分高于同品类均值的商品 |
| `Q18_view_summary.png` | Q18 视图查询 | 10 行汇总，列含 `orders / revenue / loyal_pct` |

## B. 索引与执行计划（放在 `report/sql_screenshots/`）

在**同一个** Query Tool 窗口一次性执行 `sql/03_index_and_explain.sql`，截三张 `EXPLAIN (ANALYZE, BUFFERS)` 结果，并把每张的 **Scan 类型 / Planning Time / Execution Time / Buffers** 填入 `report/sql_performance.md` 的表格（不填推测值）：

| 文件名 | 对应实验 | 关注点 |
|---|---|---|
| `P1_explain_baseline.png` | 无索引 `customer_noidx` | 预期 `Seq Scan`，记录实际耗时 |
| `P2_explain_category_index.png` | 建 `idx_noidx_category` 后 | 对比是否走 `Bitmap Index Scan / Index Scan` 及耗时变化 |
| `P3_explain_composite_index.png` | 建复合索引后 | 对比两条件过滤计划的 Buffers 变化 |

> 小表（3,900 行）上顺序扫描未必更慢，结论以实测为准，这本身就是面试可讲的点。

## C. Power BI（放在 `powerbi/`）

先按 `F5` 或用主页「刷新」让新模型加载数据（当前打开时有"关系已更改，需要手动刷新"提示）。截整窗或面板特写：

| 文件名 | 截图内容 | 验收标准 |
|---|---|---|
| `powerbi/model_view_star_schema.png` | 模型视图 | 看到 `customer` 在中心，`dim_product / dim_category / dim_age_group` 通过 3 条关系连向它，`TopNSelector` 独立无关系；不出现"关系已更改"警告 |
| `powerbi/measures_folders.png` | 数据窗格展开 `customer` 表 | 出现 `01 基础度量`、`02 比率度量`、`03 动态 Top N` 三个文件夹；展开第三组可见 `Item Rank / TopN Value / TopN Flag` |
| `powerbi/dashboard_preview.png`（覆盖旧图） | 第 1 页总览整页 | 5 张 KPI 卡片为完整金额（$233,081 / $59.76 / 3,900 / 3.75 / 43.0%），切片器无滚动条，图表有数据 |
| `powerbi/dashboard_page2_top10.png` | 第 2 页默认状态 | Top 5/10/15/20/25 五个磁贴；条形图默认 Top 10，Blouse 171 单排第 1；明细表有 25 行、含"订单量排名"列 |
| `powerbi/dashboard_page2_top5.png` | 第 2 页点选 **Top 5** 后 | 条形图条数减少到约 5 个商品（与明细表 `订单量排名 <= 5` 一致）——**这张是动态 Top N 生效的唯一直接证据，务必拍** |
| `powerbi/customer_behavior_dashboard.pdf`（覆盖旧文件） | 文件 → 导出 → PDF | 至少包含两页；若只导出当前页，切到第 2 页再导一次合并 |

## D. Python 工程化（可选，但推荐，放在 `report/`）

| 文件名 | 截图内容 |
|---|---|
| `report/pytest_passed.png` | 终端执行 `python -m pytest -q`，最后一行 `8 passed` |
| `report/pipeline_run.png` | 终端执行 `python -m src.run`，显示输出的 5 个文件路径与"核心口径" JSON |

## E. 提交与同步

截完图后把文件放入对应目录，然后：

```bash
cd "C:/Users/22369/WorkBuddy/spaces/2026_12_16_15-08-43/customer-behavior-analysis-yxm"
git add -A
git commit -m "docs: add advanced SQL / model / dashboard screenshots"
git push origin main
```

若刷新时 Desktop 报错，直接把报错弹窗截图发出来即可定位。
