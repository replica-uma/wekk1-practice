"""CSV 数据摘要 CLI —— 阶段一工程练习参考实现。

只读输入文件并输出 JSON，不涉及任何危险操作和外部凭据。
"""
from __future__ import annotations

import argparse
import json
import logging
import sys
from dataclasses import asdict, dataclass
from pathlib import Path

import pandas as pd

logger = logging.getLogger("csv_summary")


class CsvSummaryError(Exception):
    """可预期的用户输入错误；与程序 bug 区分，便于分类处理。"""


@dataclass
class ColumnStats:
    name: str
    dtype: str
    missing_rate: float
    mean: float | None = None
    std: float | None = None


@dataclass
class Summary:
    source: str
    rows: int
    columns: int
    column_stats: list[ColumnStats]


def load_csv(path: Path) -> pd.DataFrame:
    """输入校验前置，避免让 pandas 的底层异常泄漏给使用者。"""
    if not path.exists():
        raise CsvSummaryError(f"文件不存在: {path}")
    if path.suffix.lower() != ".csv":
        raise CsvSummaryError(f"仅支持 .csv 文件: {path}")
    try:
        return pd.read_csv(path)
    except (pd.errors.EmptyDataError, pd.errors.ParserError) as exc:
        raise CsvSummaryError(f"CSV 解析失败: {exc}") from exc


def summarize(frame: pd.DataFrame, source: str) -> Summary:
    column_stats: list[ColumnStats] = []
    for name in frame.columns:
        series = frame[name]
        # 缺失率是统计摘要的核心指标，四舍五入到 4 位便于阅读与比较。
        missing_rate = round(float(series.isna().mean()), 4)
        mean: float | None = None
        std: float | None = None
        if pd.api.types.is_numeric_dtype(series):
            numeric = series.dropna()
            if not numeric.empty:
                mean = float(numeric.mean())
                # 单样本无离散度可言，显式置 0 而不是产出 NaN。
                std = float(numeric.std(ddof=0)) if len(numeric) > 1 else 0.0
        column_stats.append(
            ColumnStats(
                name=str(name),
                dtype=str(series.dtype),
                missing_rate=missing_rate,
                mean=mean,
                std=std,
            )
        )
    return Summary(
        source=source,
        rows=int(len(frame)),
        columns=int(frame.shape[1]),
        column_stats=column_stats,
    )


def to_dict(summary: Summary) -> dict:
    """dataclass 递归转 dict，交给 json.dumps 序列化。"""
    return asdict(summary)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="输出 CSV 的结构与缺失率摘要")
    parser.add_argument("csv_path", type=Path, help="CSV 文件路径")
    parser.add_argument("--output", type=Path, help="将 JSON 结果写入该文件")
    parser.add_argument("--verbose", action="store_true", help="输出调试日志")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    logging.basicConfig(
        level=logging.DEBUG if args.verbose else logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s %(message)s",
    )
    try:
        frame = load_csv(args.csv_path)
        summary = summarize(frame, str(args.csv_path))
    except CsvSummaryError as exc:
        logger.error("输入错误: %s", exc)
        return 2
    payload = json.dumps(to_dict(summary), ensure_ascii=False, indent=2)
    if args.output:
        args.output.write_text(payload, encoding="utf-8")
        logger.info("结果已写入 %s", args.output)
    else:
        print(payload)
    return 0


if __name__ == "__main__":
    sys.exit(main())
