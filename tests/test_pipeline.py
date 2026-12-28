"""数据流水线单元测试：覆盖清洗规则、维度主键与质量断言。"""

from __future__ import annotations

import pytest

from src.clean import AGE_LABELS, build_dimensions, clean_dataframe, load_raw, summarize
from src.validate import ValidationError, assert_all_passed, validate_clean, validate_raw

RAW = "data/customer_shopping_behavior.csv"


@pytest.fixture(scope="module")
def raw_df():
    return load_raw(RAW)


@pytest.fixture(scope="module")
def cleaned_df(raw_df):
    return clean_dataframe(raw_df)


def test_raw_quality_checks(raw_df):
    assert_all_passed(validate_raw(raw_df))


def test_clean_output_shape_and_columns(cleaned_df):
    assert cleaned_df.shape == (3900, 19)
    assert "promo_code_used" not in cleaned_df.columns
    assert "purchase_amount" in cleaned_df.columns


def test_category_median_imputation(raw_df, cleaned_df):
    """填充值应等于同品类评分中位数，而不是全局中位数。"""
    missing_rows = raw_df[raw_df["Review Rating"].isna()].index
    assert len(missing_rows) == 37
    for cat in raw_df["Category"].unique():
        idx = [i for i in missing_rows if raw_df.loc[i, "Category"] == cat]
        if not idx:
            continue
        expected = raw_df.loc[raw_df["Category"] == cat, "Review Rating"].median()
        assert (cleaned_df.loc[idx, "review_rating"] == expected).all()


def test_feature_engineering(cleaned_df):
    assert set(cleaned_df["age_group"].unique()) == set(AGE_LABELS)
    assert set(cleaned_df["purchase_frequency_days"].unique()) == {7, 14, 30, 90, 365}
    assert cleaned_df["purchase_frequency_days"].isna().sum() == 0


def test_reference_metrics(cleaned_df):
    s = summarize(cleaned_df)
    assert s["total_revenue"] == 233081
    assert s["avg_purchase"] == 59.76
    assert s["avg_rating"] == 3.75
    assert s["segment_counts"] == {"New": 83, "Returning": 701, "Loyal": 3116}


def test_dimensions_have_unique_keys(cleaned_df):
    dims = build_dimensions(cleaned_df)
    assert len(dims["dim_product"]) == 25
    assert len(dims["dim_category"]) == 4
    assert len(dims["dim_age_group"]) == 4
    assert dims["dim_product"]["item_purchased"].is_unique
    assert dims["dim_category"]["category"].is_unique
    assert dims["dim_age_group"]["age_group"].is_unique


def test_validate_clean_rejects_duplicate_id(cleaned_df):
    bad = cleaned_df.copy()
    bad.loc[1, "customer_id"] = bad.loc[0, "customer_id"]
    with pytest.raises(ValidationError, match="customer_id"):
        assert_all_passed(validate_clean(bad))


def test_validate_clean_rejects_null(cleaned_df):
    bad = cleaned_df.copy()
    bad.loc[0, "review_rating"] = None
    with pytest.raises(ValidationError, match="缺失"):
        assert_all_passed(validate_clean(bad))
