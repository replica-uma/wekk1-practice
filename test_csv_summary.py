"""csv_summary 的单元测试：正常路径 + 输入错误路径。"""
import json

import pandas as pd
import pytest

from csv_summary import CsvSummaryError, load_csv, main, summarize, to_dict


def test_summarize_numeric_and_missing():
    frame = pd.DataFrame({"age": [20, None, 30], "name": ["a", "b", None]})
    summary = summarize(frame, "test.csv")
    assert summary.rows == 3
    assert summary.columns == 2
    age = next(column for column in summary.column_stats if column.name == "age")
    assert age.mean == pytest.approx(25.0)
    assert age.missing_rate == pytest.approx(1 / 3, abs=1e-4)
    name = next(column for column in summary.column_stats if column.name == "name")
    assert name.mean is None


def test_to_dict_is_json_serializable():
    frame = pd.DataFrame({"x": [1, 2, 3]})
    payload = json.dumps(to_dict(summarize(frame, "t.csv")), ensure_ascii=False)
    assert json.loads(payload)["rows"] == 3


def test_load_csv_rejects_missing_file(tmp_path):
    with pytest.raises(CsvSummaryError):
        load_csv(tmp_path / "nope.csv")


def test_load_csv_rejects_wrong_suffix(tmp_path):
    txt = tmp_path / "data.txt"
    txt.write_text("a,b\n1,2\n", encoding="utf-8")
    with pytest.raises(CsvSummaryError):
        load_csv(txt)


def test_main_returns_2_on_bad_input(tmp_path):
    assert main([str(tmp_path / "nope.csv")]) == 2


def test_main_writes_json(tmp_path):
    csv = tmp_path / "sample.csv"
    csv.write_text("x\n1\n2\n", encoding="utf-8")
    out = tmp_path / "out.json"
    assert main([str(csv), "--output", str(out)]) == 0
    data = json.loads(out.read_text(encoding="utf-8"))
    assert data["rows"] == 2
    assert data["columns"] == 1
