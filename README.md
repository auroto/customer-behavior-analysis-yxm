# 零售顾客消费行为分析：Python → PostgreSQL → Power BI 端到端项目

> 复现并二次改造自 [amlanmohanty1/customer-trends-data-analysis-SQL-Python-PowerBI](https://github.com/amlanmohanty1/customer-trends-data-analysis-SQL-Python-PowerBI)（MIT）。
> 用同一个项目串起数据清洗、SQL 业务分析与 BI 看板，适合作为数据分析/数据运营实习作品集。

![Power BI 一页看板预览](powerbi/dashboard_preview.png)

> 上图为 Power BI Desktop 导出 PDF（`powerbi/customer_behavior_dashboard.pdf`）的渲染版；5 页作品集展示稿见 [`report/presentation.pdf`](report/presentation.pdf)。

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
├── LICENSE                           MIT（保留原作者版权声明）
├── data/                 原始与清洗后 CSV
├── notebooks/
│   ├── 01_data_cleaning_eda.ipynb   缺失值填充、列名规范、特征工程（已执行，含输出）
│   └── 02_load_to_postgres.ipynb    写入 PostgreSQL 并回读验证
├── sql/
│   ├── 00_data_dictionary.md        数据字典与口径说明
│   └── 01_business_questions.sql    Q1–Q10（Q8 用 DENSE_RANK 改造）+ Q11–Q12 自编题
├── powerbi/
│   ├── measures.dax                  7 条 DAX 度量值（可直接复制粘贴）
│   ├── DAX_measures.md               度量值口径与一页看板版式
│   ├── customer_behavior_dashboard/  当前主版本 PBIP（Power BI Desktop 保存版，含 .platform）
│   ├── customer_behavior_dashboard_v1/  初版 PBIP 归档（版本对照）
│   ├── customer_behavior_dashboard.pdf  Desktop 导出的一页看板 PDF
│   ├── dashboard_preview.png         看板预览图（由上面的 PDF 渲染，README 首屏使用）
│   └── 看板搭建操作步骤.md              手动搭建兜底步骤
├── report/
│   ├── project_report.md            1 页中文分析报告
│   ├── sql_screenshots/              SQL 逐题截图（00_overview ~ Q12，13 张 + 命名说明）
│   ├── presentation.pdf             5 页项目展示 PDF（可直接投递/预览）
│   └── presentation/
│       └── presentation.pptx        5 页可编辑 PPT 源文件（含逐页源文件与设计说明）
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
5. 在 pgAdmin Query Tool 运行 `sql/01_business_questions.sql`，按 `report/sql_screenshots/README.md` 命名截图（仓库内已附 13 张已核对截图）。
6. 用 Power BI Desktop 打开 `powerbi/customer_behavior_dashboard/customer_behavior_dashboard.pbip` 并刷新；数据源指向本仓库 `data/customer_cleaned.csv`，换电脑时需改 `customer.tmdl` 中 M 表达式的 CSV 绝对路径。卡片已设为完整金额与 `$` 单位、切片器加高、商品柱图加 Top 10 筛选；确认渲染正常后另存为 `.pbix` 并导出 PDF / PNG（仓库内已附 Desktop 导出的 `customer_behavior_dashboard.pdf`）。
7. 展示稿见 `report/presentation.pdf` 与 `report/presentation/presentation.pptx`（封面 → 数据链路与口径 → 收入结构与客群 → 订阅/折扣反直觉结论 → 行动建议）。

> 密码安全：notebook 使用 `getpass` / 环境变量 `PG_PASSWORD`，不要把密码提交到仓库。

## 来源与诚信说明
原始业务问题、数据集与 Q1–Q10 来自 Amlan Mohanty 的开源项目（MIT，链接见 `refs/source_project.md`，配 [YouTube 全程视频](https://www.youtube.com/watch?v=5PrZvPeUw60)）。本项目重新组织目录、补充数据字典与口径核对、修正 Q5 排序、将 Q8 改为 DENSE_RANK 并列排名、新增 Q11/Q12 及中文分析报告。使用 AI 辅助调试与文档整理，本人负责需求拆解、结果核对与结论呈现。
