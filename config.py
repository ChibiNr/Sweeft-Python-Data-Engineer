import os
from pathlib import Path
API = "5NAK1YWHHCLOTPTI"
BASE_URL = "https://www.alphavantage.co/query"
SYMBOLS = ["AAPL", "GOOG", "MSFT"]
BASE_DIR = Path(__file__).parent
RAW_DATA_FOLDER = BASE_DIR / "raw_data"
DATABASE_URL = "sqlite:///stock_data.db"
RAW_DATA_FOLDER.mkdir(exist_ok=True)
REQUEST_DELAY = 12