"""数据质量校验：入库前断言 + Markdown 质量报告输出。"""

from __future__ import annotations

from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

EXPECTED_COLUMNS = (
    "customer_id", "age", "gender", "item_purchased", "category", "purchase_amount",
    "location", "size", "color", "season", "review_rating", "subscription_status",
    "shipping_type", "discount_applied", "previous_purchases", "payment_method",
    "frequency_of_purchases", "age_group", "purchase_frequency_days",
)
EXPECTED_CATEGORIES = {"Clothing", "Accessories", "Footwear", "Outerwear"}
EXPECTED_AGE_GROUPS = {"Young Adult", "Adult", "Middle-aged", "Senior"}
EXPECTED_FREQUENCY_DAYS = {7, 14, 30, 90, 365}
REFERENCE_TOTALS = {"total_revenue": 233081, "avg_purchase": 59.76, "avg_rating": 3.75}


class ValidationError(AssertionError):
    """关键数据质量断言失败时抛出。"""


def _check(name: str, passed: bool, detail: str) -> dict[str, str]:
    return {"name": name, "status": "PASS" if passed else "FAIL", "detail": detail}


def validate_raw(raw: pd.DataFrame) -> list[dict[str, str]]:
    """清洗前质量检查：定量记录原始缺失与冗余列一致性。"""
    rating_missing = int(raw["Review Rating"].isna().sum())
    same = bool((raw["Discount Applied"] == raw["Promo Code Used"]).all())
    return [
        _check("原始行数 = 3900", len(raw) == 3900, f"实际 {len(raw)} 行"),
        _check("原始列数 = 18", raw.shape[1] == 18, f"实际 {raw.shape[1]} 列"),
        _check("评分缺失数 = 37", rating_missing == 37, f"实际 {rating_missing} 个"),
        _check("折扣列与优惠码列逐行一致", same, "可按同品类中位数填充并删除冗余列"),
    ]


def validate_clean(df: pd.DataFrame, strict_reference: bool = True) -> list[dict[str, str]]:
    """清洗后断言：结构、唯一性、缺失、值域、枚举、口径参考值。"""
    results: list[dict[str, str]] = []
    results.append(_check("列集合与顺序 = 19 列标准表", tuple(df.columns) == EXPECTED_COLUMNS,
                          f"实际 {df.shape[1]} 列"))
    results.append(_check("行数 = 3900", len(df) == 3900, f"实际 {len(df)} 行"))
    dup = int(df["customer_id"].duplicated().sum())
    results.append(_check("customer_id 唯一且非空", dup == 0 and df["customer_id"].notna().all(),
                          f"重复 {dup} 个"))
    nulls = int(df.isna().sum().sum())
    results.append(_check("全表缺失值 = 0", nulls == 0, f"实际 {nulls} 个"))
    amount_ok = bool(df["purchase_amount"].between(20, 100).all())
    results.append(_check("purchase_amount ∈ [20, 100]", amount_ok,
                          f"实际 [{df['purchase_amount'].min()}, {df['purchase_amount'].max()}]"))
    rating_ok = bool(df["review_rating"].between(2.5, 5.0).all())
    results.append(_check("review_rating ∈ [2.5, 5.0]", rating_ok,
                          f"实际 [{df['review_rating'].min()}, {df['review_rating'].max()}]"))
    cats_ok = set(df["category"].unique()) == EXPECTED_CATEGORIES
    results.append(_check("category 为 4 个预期品类", cats_ok,
                          ", ".join(sorted(df["category"].unique()))))
    groups_ok = set(df["age_group"].astype(str).unique()) == EXPECTED_AGE_GROUPS
    results.append(_check("age_group 为 4 个等频分箱", groups_ok,
                          ", ".join(sorted(df["age_group"].astype(str).unique()))))
    days_ok = set(df["purchase_frequency_days"].unique()) == EXPECTED_FREQUENCY_DAYS
    results.append(_check("purchase_frequency_days 映射完整", days_ok,
                          str(sorted(int(v) for v in df["purchase_frequency_days"].unique()))))
    results.append(_check("冗余列 promo_code_used 已删除", "promo_code_used" not in df.columns,
                          "仅保留 discount_applied"))

    if strict_reference:
        total = int(df["purchase_amount"].sum())
        avg = round(float(df["purchase_amount"].mean()), 2)
        rating = round(float(df["review_rating"].mean()), 2)
        ref_ok = (total == REFERENCE_TOTALS["total_revenue"]
                  and avg == REFERENCE_TOTALS["avg_purchase"]
                  and rating == REFERENCE_TOTALS["avg_rating"])
        results.append(_check("核心口径与报告一致", ref_ok,
                              f"总营收 {total} / 均消 {avg} / 均分 {rating}"))
    return results


def assert_all_passed(results: list[dict[str, str]]) -> None:
    """任一校验失败即中断流水线，避免脏数据入库。"""
    failed = [r for r in results if r["status"] != "PASS"]
    if failed:
        raise ValidationError("; ".join(f"{r['name']}: {r['detail']}" for r in failed))


def write_quality_report(
    raw_results: list[dict[str, str]],
    clean_results: list[dict[str, str]],
    dims: dict[str, pd.DataFrame],
    path: str | Path,
) -> Path:
    """输出可附在简历/GitHub 中的数据质量报告。"""
    out = Path(path)
    out.parent.mkdir(parents=True, exist_ok=True)
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    lines = [
        "# 数据质量校验报告",
        "",
        f"> 由 `python -m src.run` 自动生成 · {now}",
        "",
        "## 1. 清洗前（原始 CSV）",
        "",
        "| 检查项 | 结果 | 说明 |",
        "|---|---|---|",
    ]
    for r in raw_results:
        lines.append(f"| {r['name']} | {r['status']} | {r['detail']} |")
    lines += ["", "## 2. 清洗后（入库前断言）", "", "| 检查项 | 结果 | 说明 |", "|---|---|---|"]
    for r in clean_results:
        lines.append(f"| {r['name']} | {r['status']} | {r['detail']} |")
    lines += ["", "## 3. 星型维度表", "", "| 维度表 | 行数 | 主键 |", "|---|---:|---|"]
    pk_map = {"dim_product": "item_purchased", "dim_category": "category", "dim_age_group": "age_group"}
    for name, dim in dims.items():
        lines.append(f"| `{name}` | {len(dim)} | `{pk_map[name]}` |")
    lines.append("")
    out.write_text("\n".join(lines), encoding="utf-8")
    return out
