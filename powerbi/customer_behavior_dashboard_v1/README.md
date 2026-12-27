# 顾客消费行为总览 · Power BI 看板项目（PBIP，初版归档）

> 这是最初生成的 PBIP 初版（v1），保留作版本对照。当前主版本为上一层目录的 `../customer_behavior_dashboard/`（已在 Power BI Desktop 中打开、保存并导出 `../customer_behavior_dashboard.pdf`），日常复现与展示请以主版本为准。

这是用文本格式（PBIP / PBIR / TMDL）定义好的一页 Power BI 看板，含完整数据模型、7 个度量值和 16 个视觉对象。

## 打开方式（约 1 分钟）

1. 打开 **Power BI Desktop**（Microsoft Store 版已支持打开 PBIP）。
2. `文件 → 打开 → 选择本文件夹里的 customer_behavior_dashboard.pbip`。
3. 首次打开若提示刷新数据，点 **刷新**；数据源指向本仓库 `data/customer_cleaned.csv`（绝对路径写在 `customer_behavior_dashboard.SemanticModel/definition/tables/customer.tmdl` 的 M 表达式里，换电脑后改这一行的路径即可）。
4. `文件 → 另存为 → customer_behavior_dashboard.pbix`，即得到标准 `.pbix` 文件。

## 看板内容（1280 × 720，一页）

- **顶部 5 张 KPI 卡片**：总营收 $233,081、平均客单价 $59.76、顾客数 3,900、平均评分 3.75、折扣率 43.0%
- **左侧 5 个切片器**：season、category、gender、discount_applied、subscription_status（全页联动）
- **中部 3 张图**：各品类收入、各年龄段收入、订阅 vs 非订阅平均消费
- **底部 3 张图**：商品订单量 Top 10、折扣 vs 非折扣平均评分、品类 × 折扣折扣率矩阵

## 度量值

见上一层目录 `../measures.dax`（或在模型 `customer` 表中查看已内置的 7 个度量值）。

## 视觉对象与业务题对应

| 视觉对象 | 对应 SQL | 关键结论 |
|---|---|---|
| 各品类收入 | Q10 / 品类结构 | Clothing 收入最高 $104,264 |
| 订阅平均消费 | Q5 | 订阅 $59.49 < 非订阅 $59.87 |
| 折扣平均评分 | Q11 | 折扣 3.74 vs 非折扣 3.76，客单价 $59.28 vs $60.13 |
| 商品订单量 Top 10 | Q8 | 品类内 Top3 商品 |
| 品类 × 折扣矩阵 | Q6 | 折扣使用占比 |
