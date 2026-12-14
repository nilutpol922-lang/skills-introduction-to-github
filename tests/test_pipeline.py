import logging
import tempfile
import unittest
from pathlib import Path

import pandas as pd

from src.analyze import analyze_data
from src.clean import clean_data
from src.ingest import load_input_data
from src.main import run_pipeline


class PipelineTests(unittest.TestCase):
    def test_ingest_reads_all_csv_files(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            directory = Path(temporary_directory)
            pd.DataFrame({"value": [1]}).to_csv(directory / "a.csv", index=False)
            pd.DataFrame({"value": [2]}).to_csv(directory / "b.csv", index=False)
            data = load_input_data(directory)
        self.assertEqual(data["value"].tolist(), [1, 2])

    def test_ingest_reads_all_excel_worksheets(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            directory = Path(temporary_directory)
            path = directory / "workbook.xlsx"
            with pd.ExcelWriter(path) as writer:
                pd.DataFrame({"value": [1]}).to_excel(
                    writer, sheet_name="first", index=False
                )
                pd.DataFrame({"value": [2]}).to_excel(
                    writer, sheet_name="second", index=False
                )
            data = load_input_data(directory)
        self.assertEqual(data["value"].tolist(), [1, 2])

    def test_clean_normalizes_names_and_removes_duplicate_rows(self):
        data = pd.DataFrame([[" x ", 1], [" x ", 1]], columns=[" value ", "value"])
        with self.assertLogs("src.clean", level=logging.WARNING):
            cleaned = clean_data(data)
        self.assertEqual(cleaned.columns.tolist(), ["value", "value_2"])
        self.assertEqual(len(cleaned), 1)

    def test_analysis_writes_statistics_and_trend_chart(self):
        data = pd.DataFrame(
            {"event_date": ["2024-01-01", "2024-01-02"], "value": [1, 3]}
        )
        with tempfile.TemporaryDirectory() as temporary_directory:
            results = analyze_data(data, temporary_directory)
            output = Path(temporary_directory)
            self.assertEqual(results["statistics"]["value"]["mean"], 2)
            self.assertIn("trend.png", results["charts"])
            self.assertTrue((output / "trend.png").is_file())

    def test_pipeline_writes_outputs(self):
        project_root = Path(__file__).resolve().parent.parent
        with tempfile.TemporaryDirectory() as temporary_directory:
            output = Path(temporary_directory)
            run_pipeline(project_root / "data" / "input", output)
            self.assertTrue((output / "cleaned.csv").is_file())
            self.assertTrue((output / "report.md").is_file())
            self.assertIn("Summary statistics", (output / "report.md").read_text())


if __name__ == "__main__":
    unittest.main()
