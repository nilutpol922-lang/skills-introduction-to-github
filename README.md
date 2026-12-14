# Python Data Analysis Pipeline

A minimal Python 3.11 pipeline that reads CSV and Excel files, validates and cleans
their contents, calculates summary statistics, and writes charts and a Markdown
report.

## Setup

Create a Python 3.11 environment and install dependencies:

```bash
python -m pip install -r requirements.txt
```

Place `.csv`, `.xls`, `.xlsx`, `.xlsm`, or `.xlsb` files in `data/input/`. Run the full
pipeline with:

```bash
python -m src.main
```

Results are written to `data/output/`: `cleaned.csv`, `report.md`, and PNG charts.
The pipeline logs invalid/duplicate column names, mixed data types, missing values,
duplicate rows, and IQR outliers. It reports mean, median, minimum, maximum, and
standard deviation for numeric columns, and plots a time trend when it finds a date
or time column.

To rerun the pipeline hourly (after an initial run), use:

```bash
python -m src.main --hourly
```

Input and output directories can be overridden with `--input-dir` and `--output-dir`.

Run tests with:

```bash
python -m unittest discover -s tests
```
