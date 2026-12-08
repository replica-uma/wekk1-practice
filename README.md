# Week 1 练习：CSV 数据摘要 CLI

阶段一第一个工程练习。目标不是"跑通就行"，而是把你从 pandas 脚本用户
推到能写工程代码的人。

## 怎么用这份材料

**先自己写 30 分钟**（只看下面的需求规格，不看参考实现），卡住超过 20 分钟
再看 `csv_summary.py`。抄参考实现不算完成，自己写出来的才算。

## 需求规格

写一个命令行工具：输入一个 CSV 路径，输出每列的：

- 列名、数据类型
- 缺失率（0–1 之间）
- 数值列的均值与标准差（非数值列这两项为 null）

要求：

1. 用 `argparse`，支持 `--output <路径>` 把 JSON 写文件，不写则打印到 stdout
2. 用 `dataclass` 定义结构化结果，不要直接拼 dict
3. 用 `logging`，不要 `print` 调试信息
4. 文件不存在 / 后缀不是 .csv / 解析失败 → 退出码 2，并给出清晰错误信息
5. 代码行数 ≥ 100（不含空行），函数拆分，单函数尽量 ≤ 30 行
6. 写 pytest 单测覆盖：正常摘要、JSON 可序列化、三种错误路径

## 运行命令

Git Bash：

```bash
python -m venv .venv
source .venv/Scripts/activate
python -m pip install -r requirements.txt
python csv_summary.py sample.csv
python csv_summary.py sample.csv --output out.json --verbose
python -m pytest -q
```

PowerShell：

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python csv_summary.py sample.csv
python -m pytest -q
```

Python 版本要求 3.10+（代码用了 `X | None` 类型语法）。
依赖版本写在 `requirements.txt`，安装后可用 `python -m pip freeze` 核对。

## 期望输出（节选）

```json
{
  "source": "sample.csv",
  "rows": 5,
  "columns": 4,
  "column_stats": [
    {
      "name": "age",
      "dtype": "float64",
      "missing_rate": 0.2,
      "mean": 29.0,
      "std": 4.69041575982343
    }
  ]
}
```

## 验收标准（周日自查）

- [ ] `python -m pytest -q` 全部通过（≥ 6 个测试）
- [ ] `python csv_summary.py sample.csv` 输出合法 JSON
- [ ] 传一个不存在的文件，退出码为 2
- [ ] 代码已推到 GitHub，README 能让人 3 分钟看懂
- [ ] 自己写的代码（不是抄的）在仓库里
