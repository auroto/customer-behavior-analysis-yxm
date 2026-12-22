# 零售顾客消费行为分析：Python → PostgreSQL → Power BI 端到端项目

> 复现并二次改造自 [amlanmohanty1/customer-trends-data-analysis-SQL-Python-PowerBI](https://github.com/amlanmohanty1/customer-trends-data-analysis-SQL-Python-PowerBI)（MIT）。
> 用同一个项目串起数据清洗、SQL 业务分析与 BI 看板，适合作为数据分析/数据运营实习作品集。

## 业务问题
公司希望利用消费者购物数据识别趋势、提升客户参与度、优化营销与产品策略：哪些因素（折扣、评分、季节、配送、订阅）与消费金额和客户分群相关？

## 技术栈
Python (pandas / SQLAlchemy) · PostgreSQL · Power BI Desktop · Git

## 数据
- 原始：`data/customer_shopping_behavior.csv` — 3,900 行 × 18 列（来源见 `refs/source_project.md`）
- 清洗后：`data/customer_cleaned.csv` — 3,900 行 × 19 列
- 字段与口径：`sql/00_data_dictionary.md`（**先读这个再写 SQL**）

## 项目结构
```
├── data/                 原始与清洗后 CSV
├── notebooks/
│   ├── 01_data_cleaning_eda.ipynb   缺失值填充、列名规范、特征工程（已执行，含输出）
│   └── 02_load_to_postgres.ipynb    写入 PostgreSQL 并回读验证
├── sql/
│   ├── 00_data_dictionary.md        数据字典与口径说明
│   └── 01_business_questions.sql    Q1–Q10（Q8 用 DENSE_RANK 改造）+ Q11–Q12 自编题
├── powerbi/
│   ├── DAX_measures.md              5 个度量值与一页看板版式
│   ├── customer_behavior_dashboard.pbix   （本地完成后放入）
│   └── dashboard_preview.png             （本地完成后放入）
├── report/
│   ├── project_report.md            1 页中文分析报告
│   ├── presentation.pdf             5 页展示 PPT（本地完成后放入）
│   └── sql_screenshots/              SQL 逐题截图（本地完成后放入）
└── refs/source_project.md           来源与致谢
```

## 已完成的验证结果
- 清洗后 3900 × 19；总营收 **$233,081**，均消 **$59.76**，均分 **3.75**；`promo_code_used` 与 `discount_applied` 完全一致已删除。
- 关键结论：**订阅与折扣均未显示更高客单价**（订阅 $59.49 vs 非订阅 $59.87；折扣 $59.28 vs 非折扣 $60.13）；Loyal 客户 3116 人占 79.9%。详见 `report/project_report.md`。

## 复现步骤（Windows）
1. 安装 Python 3.12 + PostgreSQL（端口 5432）+ Power BI Desktop：
   ```bash
   pip install -r requirements.txt
   ```
2. 在 pgAdmin 中新建数据库 `customer_behavior`。
3. 打开 `notebooks/01_data_cleaning_eda.ipynb`（已内置自动定位项目根目录，输出已保存可对照），生成 `data/customer_cleaned.csv`。
4. 打开 `notebooks/02_load_to_postgres.ipynb`，输入本地 PostgreSQL 密码，将清洗表写入 `customer` 表。
5. 在 pgAdmin Query Tool 运行 `sql/01_business_questions.sql`，按 `report/sql_screenshots/README.md` 命名截图。
6. 按 `powerbi/DAX_measures.md` 建看板（直连 PostgreSQL 或导入 `customer_cleaned.csv`），导出 `dashboard_preview.png`。
7. 补完 `presentation.pdf` 与截图后 `git add . && git commit -m "feat: complete dashboard and screenshots" && git push`。

> 密码安全：notebook 使用 `getpass` / 环境变量 `PG_PASSWORD`，不要把密码提交到仓库。

## 来源与诚信说明
原始业务问题、数据集与 Q1–Q10 来自 Amlan Mohanty 的开源项目（MIT，链接见 `refs/source_project.md`，配 [YouTube 全程视频](https://www.youtube.com/watch?v=5PrZvPeUw60)）。本项目重新组织目录、补充数据字典与口径核对、修正 Q5 排序、将 Q8 改为 DENSE_RANK 并列排名、新增 Q11/Q12 及中文分析报告。使用 AI 辅助调试与文档整理，本人负责需求拆解、结果核对与结论呈现。
