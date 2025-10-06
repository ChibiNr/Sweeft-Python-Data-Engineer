import requests
import json
import pandas as pd
from datetime import datetime
from pathlib import Path
import time
import logging
from typing import List, Dict
from config import API, BASE_URL, SYMBOLS, RAW_DATA_FOLDER, REQUEST_DELAY
from database import DatabaseManager
from models import TimeSeriesDaily, StockRecord

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

class StockETL:
    def __init__(self):
        self.API = API
        self.base_url = BASE_URL
        self.symbols = SYMBOLS
        self.raw_data_folder = RAW_DATA_FOLDER
        self.db_manager = DatabaseManager()
    
    def extract(self, symbol: str) -> Dict:
        logger.info(f"Data for {symbol}...")
        
        params = {
            'function': 'TIME_SERIES_DAILY',
            'symbol': symbol,
            'apikey': self.API
        }
        
        try:
            response = requests.get(self.base_url, params=params, timeout=30)
            response.raise_for_status()
            data = response.json()
            
            if "Error Message" in data:
                raise ValueError(f"Error: {data['Error Message']}")
            if "Note" in data:
                raise ValueError(f"Limit: {data['Note']}")
            
            today = datetime.now().strftime('%Y-%m-%d')
            filename = self.raw_data_folder / f"{symbol}_{today}.json"
            
            with open(filename, 'w') as f:
                json.dump(data, f, indent=2)
            
            logger.info(f"Save - {filename}")
            return data
        
        except requests.exceptions.RequestException as e:
            logger.error(f"Error - {symbol}: {e}")
            raise
        except Exception as e:
            logger.error(f"Unexpected {symbol}: {e}")
            raise
    
    def transform(self, raw_data: Dict, symbol: str) -> pd.DataFrame:
        logger.info(f"Transform - {symbol}...")
        
        try:
            validated_data = TimeSeriesDaily(**raw_data)
            
            time_series = validated_data.time_series
            
            records = []
            for date_str, daily_data in time_series.items():
                record = {
                    'symbol': symbol,
                    'date': date_str,
                    'open': float(daily_data.open),
                    'high': float(daily_data.high),
                    'low': float(daily_data.low),
                    'close': float(daily_data.close),
                    'volume': int(daily_data.volume)
                }
                records.append(record)
            
            df = pd.DataFrame(records)
            df['daily_change_percentage'] = ((df['close'] - df['open']) / df['open']) * 100
            df['daily_change_percentage'] = df['daily_change_percentage'].round(2)
            
            df = df.rename(columns={
                'open': 'open_price',
                'high': 'high_price',
                'low': 'low_price',
                'close': 'close_price'
            })
            
            df['ext_time'] = datetime.now()
            
            logger.info(f"Transformed {len(df)} x for {symbol}")
            return df
        
        except Exception as e:
            logger.error(f"Error for {symbol}: {e}")
            raise
    
    def load(self, df: pd.DataFrame) -> tuple:
        symbol = df['symbol'].iloc[0]
        records = df.to_dict('records')
        
        inserted, skipped = self.db_manager.insert_stock_data(records)
        logger.info(f"Loaded {inserted} new records, skipped {skipped} duplicates for {symbol}")
        return inserted, skipped
    
    def run_pipeline(self, symbol: str) -> bool:
        try:
            raw_data = self.extract(symbol)
            
            df = self.transform(raw_data, symbol)
            
            self.load(df)
            
            logger.info(f"Completed {symbol}")
            return True
        
        except Exception as e:
            logger.error(f"Failed{symbol}: {e}")
            return False
    
    def run_all(self):
        results = {}
        
        for i, symbol in enumerate(self.symbols):
            success = self.run_pipeline(symbol)
            results[symbol] = success
            
            if i < len(self.symbols) - 1:
                logger.info(f"Wait {REQUEST_DELAY} s")
                time.sleep(REQUEST_DELAY)

        for symbol, success in results.items():
            status = "Good" if success else "Bad"
            logger.info(f"{symbol}: {status}")
        
        successful = sum(1 for s in results.values() if s)
        logger.info(f"\nTotal: {successful}/{len(self.symbols)} successful")


def main():
    etl = StockETL()
    etl.run_all()


if __name__ == "__main__":
    main()