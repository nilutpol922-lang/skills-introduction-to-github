import logging
from pathlib import Path

import pandas as pd


LOGGER = logging.getLogger(__name__)
SUPPORTED_EXTENSIONS = {".csv", ".xls", ".xlsx", ".xlsm", ".xlsb"}


def load_input_data(input_dir: str | Path) -> pd.DataFrame:
    """Read supported data files and worksheets from an input directory."""
    directory = Path(input_dir)
    if not directory.exists():
        LOGGER.warning("Input directory does not exist: %s", directory)
        return pd.DataFrame()

    frames = []
    for path in sorted(directory.iterdir()):
        if not path.is_file() or path.suffix.lower() not in SUPPORTED_EXTENSIONS:
            continue
        try:
            if path.suffix.lower() == ".csv":
                frames.append(pd.read_csv(path))
            else:
                worksheets = pd.read_excel(path, sheet_name=None)
                frames.extend(worksheets.values())
        except Exception:
            LOGGER.exception("Could not read input file %s", path)

    if not frames:
        LOGGER.warning("No readable CSV or Excel files found in %s", directory)
        return pd.DataFrame()
    return pd.concat(frames, ignore_index=True, sort=False)
