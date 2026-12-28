"""数据清洗与维度表构造：从原始 CSV 到标准事实表 + 星型维度表。

设计原则：
- 纯函数，不依赖当前工作目录，不做隐式 I/O（除 load_raw / save_outputs）；
- 所有业务规则集中在模块常量中，便于测试与复现；
- 与 notebooks/01_data_cleaning_eda.ipynb 的口径完全一致。
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pandas as pd

RAW_REQUIRED_COLUMNS = (
    "Customer ID",
    "Age",
    "Gender",
    "Item Purchased",
    "Category",
    "Purchase Amount (USD)",
    "Review Rating",
    "Subscription Status",
    "Discount Applied",
    "Promo Code Used",
    "Previous Purchases",
    "Frequency of Purchases",
)

FREQUENCY_MAP = {
    "Fortnightly": 14,
    "Weekly": 7,
    "Monthly": 30,
    "Quarterly": 90,
    "Bi-Weekly": 14,
    "Annually": 365,
    "Every 3 Months": 90,
}

AGE_LABELS = ["Young Adult", "Adult", "Middle-aged", "Senior"]



def load_raw(path: str | Path) -> pd.DataFrame:
    """读取原始 CSV，并校验必需字段存在。"""
    df = pd.read_csv(path)
    missing = [c for c in RAW_REQUIRED_COLUMNS if c not in df.columns]
    if missing:
        raise ValueError(f"原始文件缺少必需字段: {missing}")
    return df


def normalize_columns(df: pd.DataFrame) -> pd.DataFrame:
    """列名统一 snake_case，并规范化金额字段。"""
    out = df.copy()
    out.columns = out.columns.str.lower().str.replace(" ", "_", regex=False)
    return out.rename(columns={"purchase_amount_(usd)": "purchase_amount"})


def clean_dataframe(raw: pd.DataFrame) -> pd.DataFrame:
    """执行四步清洗：分组中位数填充 → 列名规范化 → 特征工程 → 冗余列剔除。"""
    missing = [c for c in RAW_REQUIRED_COLUMNS if c not in raw.columns]
    if missing:
        raise ValueError(f"输入缺少必需字段: {missing}")

    df = normalize_columns(raw)

    # 1. 缺失值：按同品类中位数填充，避免不同品类评分基准差异扭曲分布
    df["review_rating"] = df.groupby("category")["review_rating"].transform(
        lambda s: s.fillna(s.median())
    )

    # 2. 特征工程：年龄四分位等频分箱 + 购买频率文字映射为间隔天数
    df["age_group"] = pd.qcut(df["age"], q=4, labels=AGE_LABELS)
    mapped = df["frequency_of_purchases"].map(FREQUENCY_MAP)
    if mapped.isna().any():
        unknown = sorted(df.loc[mapped.isna(), "frequency_of_purchases"].unique())
        raise ValueError(f"出现未定义的购买频率取值: {unknown}")
    df["purchase_frequency_days"] = mapped.astype("int64")

    # 3. 冗余列校验：逐行一致才删除
    if (df["discount_applied"] == df["promo_code_used"]).all():
        df = df.drop(columns=["promo_code_used"])

    return df


def build_dimensions(df: pd.DataFrame) -> dict[str, pd.DataFrame]:
    """从清洗后的事实表派生星型模型维度表（各维度主键唯一，无扇形扩展）。"""
    dim_product = (
        df.groupby(["item_purchased", "category"], as_index=False)
        .agg(
            avg_item_rating=("review_rating", "mean"),
            item_discount_rate=("discount_applied", lambda s: (s == "Yes").mean()),
            item_orders=("customer_id", "count"),
            item_revenue=("purchase_amount", "sum"),
        )
        .round({"avg_item_rating": 2, "item_discount_rate": 4})
    )

    dim_category = (
        df.groupby("category", as_index=False)
        .agg(
            category_revenue=("purchase_amount", "sum"),
            category_orders=("customer_id", "count"),
            category_avg_rating=("review_rating", "mean"),
        )
        .round({"category_avg_rating": 2})
    )
    dim_category["category_revenue_share"] = (
        dim_category["category_revenue"] / dim_category["category_revenue"].sum()
    ).round(4)

    age_bins = df.groupby("age_group", as_index=False, observed=True).agg(
        age_min=("age", "min"),
        age_max=("age", "max"),
        group_size=("customer_id", "count"),
    )
    dim_age_group = age_bins.copy()

    return {
        "dim_product": dim_product,
        "dim_category": dim_category,
        "dim_age_group": dim_age_group,
    }


def summarize(df: pd.DataFrame) -> dict[str, Any]:
    """返回写报告和校验用的核心口径数字。"""
    seg = (
        pd.cut(df["previous_purchases"], bins=[0, 1, 10, 100], labels=["New", "Returning", "Loyal"])
        .value_counts()
        .sort_index()
        .to_dict()
    )
    return {
        "rows": int(len(df)),
        "columns": int(df.shape[1]),
        "total_revenue": int(df["purchase_amount"].sum()),
        "avg_purchase": round(float(df["purchase_amount"].mean()), 2),
        "avg_rating": round(float(df["review_rating"].mean()), 2),
        "discount_rate": round(float((df["discount_applied"] == "Yes").mean()), 4),
        "loyal_share": round(float((df["previous_purchases"] > 10).mean()), 4),
        "segment_counts": {k: int(v) for k, v in seg.items()},
    }


def save_outputs(df: pd.DataFrame, dims: dict[str, pd.DataFrame], data_dir: str | Path) -> list[Path]:
    """保存清洗后事实表与全部维度表到 data/，返回写入路径列表。"""
    out = Path(data_dir)
    out.mkdir(parents=True, exist_ok=True)
    paths = [out / "customer_cleaned.csv"]
    df.to_csv(paths[0], index=False)
    for name, dim in dims.items():
        p = out / f"{name}.csv"
        dim.to_csv(p, index=False)
        paths.append(p)
    return paths
