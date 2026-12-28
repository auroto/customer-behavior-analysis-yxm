"""命令行入口：清洗 → 校验 → 生成维度表 → 可选入库 PostgreSQL。

用法：
    python -m src.run
    python -m src.run --load --dry-run
    python -m src.run --load                    # 需设置 PG_PASSWORD 或交互输入
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from .clean import build_dimensions, clean_dataframe, load_raw, save_outputs, summarize
from .validate import assert_all_passed, validate_clean, validate_raw, write_quality_report


def main() -> None:
    parser = argparse.ArgumentParser(description="零售顾客消费行为分析：可复现数据流水线")
    parser.add_argument("--input", default="data/customer_shopping_behavior.csv", help="原始 CSV 路径")
    parser.add_argument("--data-dir", default="data", help="清洗结果与维度表输出目录")
    parser.add_argument("--quality-report", default="report/data_quality_report.md", help="数据质量报告路径")
    parser.add_argument("--load", action="store_true", help="写入 PostgreSQL")
    parser.add_argument("--host", default="localhost")
    parser.add_argument("--port", type=int, default=5432)
    parser.add_argument("--db", default="customer_behavior")
    parser.add_argument("--user", default="postgres")
    parser.add_argument("--dry-run", action="store_true", help="仅打印入库计划，不连接数据库")
    args = parser.parse_args()

    raw = load_raw(args.input)
    raw_results = validate_raw(raw)
    df = clean_dataframe(raw)
    check_results = validate_clean(df)
    assert_all_passed(check_results)

    dims = build_dimensions(df)
    paths = save_outputs(df, dims, args.data_dir)
    report = write_quality_report(raw_results, check_results, dims, args.quality_report)
    print("清洗与校验通过，已输出：")
    for p in paths:
        print(f"  {p}")
    print(f"  {report}")
    print("核心口径:", json.dumps(summarize(df), ensure_ascii=False))

    if args.load:
        from .load import DDL_STATEMENTS, load_tables, make_engine, verify_loaded

        if args.dry_run:
            print("dry-run：将写入 customer / dim_product / dim_category / dim_age_group，并执行：")
            for stmt in DDL_STATEMENTS:
                print(f"  {stmt};")
            return
        engine = make_engine(args.host, args.port, args.db, args.user)
        counts = load_tables(engine, df, dims)
        print("入库完成:", counts, "回读验证:", verify_loaded(engine))


if __name__ == "__main__":
    main()
