import argparse
import logging
from pathlib import Path

import schedule
import time

from src.analyze import analyze_data
from src.clean import clean_data
from src.ingest import load_input_data
from src.report import write_report


PROJECT_ROOT = Path(__file__).resolve().parent.parent


def run_pipeline(input_dir: str | Path, output_dir: str | Path) -> None:
    """Run ingestion, cleaning, analysis, and report generation."""
    destination = Path(output_dir)
    destination.mkdir(parents=True, exist_ok=True)
    data = clean_data(load_input_data(input_dir))
    data.to_csv(destination / "cleaned.csv", index=False)
    analysis = analyze_data(data, destination)
    write_report(analysis, destination / "report.md")
    logging.info("Pipeline complete. Results saved to %s", destination)


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="Analyze CSV and Excel data files.")
    parser.add_argument(
        "--input-dir", type=Path, default=PROJECT_ROOT / "data" / "input"
    )
    parser.add_argument(
        "--output-dir", type=Path, default=PROJECT_ROOT / "data" / "output"
    )
    parser.add_argument(
        "--hourly", action="store_true", help="Run the pipeline again every hour."
    )
    args = parser.parse_args(argv)
    logging.basicConfig(
        level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s"
    )

    run_pipeline(args.input_dir, args.output_dir)
    if args.hourly:
        schedule.every().hour.do(run_pipeline, args.input_dir, args.output_dir)
        logging.info("Hourly schedule enabled.")
        while True:
            schedule.run_pending()
            time.sleep(1)


if __name__ == "__main__":
    main()
