"""PostgreSQL 入库：显式字段类型、事务写入、主键与索引、回读验证。

密码仅来自环境变量 PG_PASSWORD 或 getpass，绝不写入代码或仓库。
"""

from __future__ import annotations

from getpass import getpass
from pathlib import Path

import pandas as pd
from sqlalchemy import Integer, Numeric, String, Text, create_engine, text
from sqlalchemy.engine import Engine

PG_DTYPES = {
    "customer_id": Integer,
    "age": Integer,
    "gender": String(20),
    "item_purchased": String(50),
    "category": String(30),
    "purchase_amount": Numeric(6, 2),
    "location": String(50),
    "size": String(10),
    "color": String(30),
    "season": String(20),
    "review_rating": Numeric(3, 2),
    "subscription_status": String(10),
    "shipping_type": String(30),
    "discount_applied": String(10),
    "previous_purchases": Integer,
    "payment_method": String(30),
    "frequency_of_purchases": String(30),
    "age_group": String(20),
    "purchase_frequency_days": Integer,
}

DIM_DTYPES = {
    "dim_product": {
        "item_purchased": String(50), "category": String(30),
        "avg_item_rating": Numeric(3, 2), "item_discount_rate": Numeric(5, 4),
        "item_orders": Integer, "item_revenue": Numeric(12, 2),
    },
    "dim_category": {
        "category": String(30), "category_revenue": Numeric(12, 2),
        "category_orders": Integer, "category_avg_rating": Numeric(3, 2),
        "category_revenue_share": Numeric(5, 4),
    },
    "dim_age_group": {
        "age_group": String(20), "age_min": Integer, "age_max": Integer, "group_size": Integer,
    },
}

DDL_STATEMENTS = (
    "ALTER TABLE customer ADD PRIMARY KEY (customer_id)",
    "CREATE INDEX IF NOT EXISTS idx_customer_category ON customer (category)",
    "CREATE INDEX IF NOT EXISTS idx_customer_item ON customer (item_purchased)",
    "CREATE INDEX IF NOT EXISTS idx_customer_age_group ON customer (age_group)",
    "CREATE INDEX IF NOT EXISTS idx_customer_discount ON customer (discount_applied)",
    "ALTER TABLE dim_product ADD PRIMARY KEY (item_purchased)",
    "ALTER TABLE dim_category ADD PRIMARY KEY (category)",
    "ALTER TABLE dim_age_group ADD PRIMARY KEY (age_group)",
)


def make_engine(host: str, port: int, db: str, user: str, password: str | None = None) -> Engine:
    """构造 SQLAlchemy 引擎；密码缺省时从 PG_PASSWORD 或交互输入获取。"""
    pwd = password or __import__("os").getenv("PG_PASSWORD") or getpass("PostgreSQL password: ")
    return create_engine(f"postgresql+psycopg2://{user}:{pwd}@{host}:{port}/{db}")


def load_tables(
    engine: Engine,
    fact: pd.DataFrame,
    dims: dict[str, pd.DataFrame],
    chunksize: int = 1000,
) -> dict[str, int]:
    """在单个事务内写入事实表与维度表，并创建主键/索引。"""
    counts: dict[str, int] = {}
    with engine.begin() as conn:
        fact.to_sql("customer", conn, if_exists="replace", index=False,
                    dtype=PG_DTYPES, chunksize=chunksize)
        counts["customer"] = len(fact)
        for name, dim in dims.items():
            dim.to_sql(name, conn, if_exists="replace", index=False,
                       dtype=DIM_DTYPES[name], chunksize=chunksize)
            counts[name] = len(dim)

        # to_sql(replace) 会重建表，因此主键/索引在写入后统一创建
        for stmt in DDL_STATEMENTS:
            conn.execute(text(stmt))
        conn.execute(text("ANALYZE customer"))
    return counts


def verify_loaded(engine: Engine) -> dict[str, float]:
    """回读行数与总营收，验证写入无丢失。"""
    with engine.connect() as conn:
        row = conn.execute(text(
            "SELECT COUNT(*), ROUND(SUM(purchase_amount), 2) FROM customer;"
        )).one()
    return {"row_count": int(row[0]), "total_revenue": float(row[1])}


def read_csvs(data_dir: str | Path) -> tuple[pd.DataFrame, dict[str, pd.DataFrame]]:
    """从 data/ 读取事实表与维度表 CSV。"""
    root = Path(data_dir)
    fact = pd.read_csv(root / "customer_cleaned.csv")
    dims = {name: pd.read_csv(root / f"{name}.csv") for name in DIM_DTYPES}
    return fact, dims
