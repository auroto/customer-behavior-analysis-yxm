# 零售顾客消费行为分析：Python → PostgreSQL → Power BI 端到端项目

> 复现并二次改造自 [amlanmohanty1/customer-trends-data-analysis-SQL-Python-PowerBI](https://github.com/amlanmohanty1/customer-trends-data-analysis-SQL-Python-PowerBI)（MIT）。
> 用同一个项目串起数据清洗、SQL 业务分析与 BI 看板，适合作为数据分析/数据运营实习作品集。

![Power BI 一页看板预览](powerbi/dashboard_preview.png)

> 上图为 Power BI Desktop 导出 PDF（`powerbi/customer_behavior_dashboard.pdf`）的渲染版；5 页作品集展示稿见 [`report/presentation.pdf`](report/presentation.pdf)。

## 业务问题
公司希望利用消费者购物数据识别趋势、提升客户参与度、优化营销与产品策略：哪些因素（折扣、评分、季节、配送、订阅）与消费金额和客户分群相关？

## 技术栈
Python (pandas / SQLAlchemy / pytest) · PostgreSQL · Power BI Desktop (TMDL / PBIR / DAX) · Git

## 数据
- 原始：`data/customer_shopping_behavior.csv` — 3,900 行 × 18 列（来源见 `refs/source_project.md`）
- 清洗后：`data/customer_cleaned.csv` — 3,900 行 × 19 列
- 维度表：`data/dim_product.csv`（25）、`dim_category.csv`（4）、`dim_age_group.csv`（4）
- 字段与口径：`sql/00_data_dictionary.md`（**先读这个再写 SQL**）

## 项目结构
```
├── LICENSE                           MIT（保留原作者版权声明）
├── src/                              可复用数据流水线（纯函数 + CLI）
│   ├── clean.py                      清洗规则、维度表构造、口径汇总
│   ├── validate.py                   入库前数据质量断言与报告输出
│   ├── load.py                       PostgreSQL 入库：显式类型 / 事务 / 主键索引
│   └── run.py                        命令行入口 python -m src.run
├── tests/test_pipeline.py            pytest 单元测试（清洗规则 + 质量断言）
├── data/
│   ├── customer_shopping_behavior.csv  原始数据 3,900 × 18
│   ├── customer_cleaned.csv            清洗后事实表 3,900 × 19
│   └── dim_product / dim_category / dim_age_group.csv  星型模型维度表
├── notebooks/
│   ├── 01_data_cleaning_eda.ipynb    调用 src 并展示真实输出（已执行）
│   └── 02_load_to_postgres.ipynb     调用 src.load 写入 PostgreSQL
├── sql/
│   ├── 00_data_dictionary.md         数据字典与口径说明
│   ├── 01_business_questions.sql     Q1–Q12 基础业务查询
│   ├── 02_advanced_sql.sql           Q13–Q18 进阶：维表 JOIN / 窗口函数族 / 视图
│   └── 03_index_and_explain.sql      索引与 EXPLAIN ANALYZE 对照实验
├── powerbi/
│   ├── measures.dax                  10 条 DAX 度量值（可直接复制粘贴）
│   ├── DAX_measures.md               度量值口径、星型模型与两页看板版式
│   ├── customer_behavior_dashboard/  主版 PBIP（5 张表 + 2 页 + 20 个视觉对象）
│   ├── customer_behavior_dashboard_v1/  初版单表 PBIP 归档（版本对照）
│   ├── customer_behavior_dashboard.pdf  Desktop 导出的一页看板 PDF
│   ├── dashboard_preview.png         看板预览图（由 PDF 渲染，README 首屏使用）
│   └── 看板搭建操作步骤.md              手动搭建兜底步骤
├── report/
│   ├── project_report.md             1 页中文分析报告
│   ├── data_quality_report.md        数据质量校验报告（自动生成）
│   ├── sql_performance.md            EXPLAIN ANALYZE 性能验证记录（待实测填写）
│   ├── screenshot_checklist.md       截图清单与命名规范
│   ├── sql_screenshots/              已核对的 SQL 运行截图（00_overview ~ Q12）
│   ├── presentation.pdf              5 页项目展示 PDF
│   └── presentation/presentation.pptx  5 页可编辑 PPT 源文件
└── refs/source_project.md            来源与致谢
```

## 已完成的验证结果
- **数据质量**：`report/data_quality_report.md` 全部 PASS — 3900 × 19、`customer_id` 唯一、缺失 0、金额 [20,100]、评分 [2.5,5.0]；`promo_code_used` 与 `discount_applied` 一致已删除；`python -m pytest -q` **8 passed**。
- **核心口径**：清洗后 3900 × 19；总营收 **$233,081**，均消 **$59.76**，均分 **3.75**；
- **关键结论**：**订阅与折扣均未显示更高客单价**（订阅 $59.49 vs 非订阅 $59.87；折扣 $59.28 vs 非折扣 $60.13）；Loyal 客户 3116 人占 79.9%。详见 `report/project_report.md`。
- **SQL**：基础 12 题 + 进阶 6 题（Q13–Q18，维表 JOIN、`ROW_NUMBER/RANK/DENSE_RANK`、`SUM() OVER` 累计占比、`NTILE`、`EXISTS`、视图），全部通过 PostgreSQL 语法解析（pglast）；进阶题逻辑经 DuckDB 实跑验证。

## 复现步骤（Windows）
1. 安装 Python 3.12 + PostgreSQL（端口 5432）+ Power BI Desktop：
   ```bash
   pip install -r requirements.txt
   ```
2. 在 pgAdmin 中新建数据库 `customer_behavior`。
3. 一键复现清洗、校验与维度表（等价于运行 `notebooks/01_data_cleaning_eda.ipynb`）：
   ```bash
   python -m src.run
   python -m pytest -q
   ```
4. 写入 PostgreSQL（密码来自 `PG_PASSWORD` 或交互输入；`--dry-run` 可预览入库计划）：
   ```bash
   python -m src.run --load
   ```
   等价 notebook：`notebooks/02_load_to_postgres.ipynb`。
5. 在 pgAdmin Query Tool 依次运行 `sql/01_business_questions.sql`、`sql/02_advanced_sql.sql`、`sql/03_index_and_explain.sql`，按 `report/screenshot_checklist.md` 截图并填写 `report/sql_performance.md`。
6. 用 Power BI Desktop 打开 `powerbi/customer_behavior_dashboard/customer_behavior_dashboard.pbip` 并刷新；数据源路径已参数化为 `DataFolder`（定义在 `SemanticModel/definition/expressions.tmdl`），换电脑只需改这一处。模型含事实表 `customer` + 维度表 `dim_product / dim_category / dim_age_group` + 参数表 `TopNSelector`，两页看板；确认渲染正常后另存为 `.pbix` 并导出 PDF / PNG。
7. 展示稿见 `report/presentation.pdf` 与 `report/presentation/presentation.pptx`。

> 密码安全：notebook 使用 `getpass` / 环境变量 `PG_PASSWORD`，不要把密码提交到仓库。

## 来源与诚信说明
原始业务问题、数据集与 Q1–Q10 来自 Amlan Mohanty 的开源项目（MIT，链接见 `refs/source_project.md`，配 [YouTube 全程视频](https://www.youtube.com/watch?v=5PrZvPeUw60)）。本项目重新组织目录、补充数据字典与口径核对、修正 Q5 排序、将 Q8 改为 DENSE_RANK 并列排名、新增 Q11/Q12 及中文分析报告。使用 AI 辅助调试与文档整理，本人负责需求拆解、结果核对与结论呈现。
