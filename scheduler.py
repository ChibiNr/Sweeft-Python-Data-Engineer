import schedule
import time
import logging
from datetime import datetime
from etl_pipeline import StockETL

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('etl_scheduler.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

def run_etl_job():
    try:
        etl = StockETL()
        etl.run_all()
        logger.info("Completed")
    except Exception as e:
        logger.error(f"Failed: {e}")


def main():
    logger.info("Daily run at 18:00")
    
    schedule.every().day.at("18:00").do(run_etl_job)
    
    try:
        while True:
            schedule.run_pending()
            time.sleep(60)
    except KeyboardInterrupt:
        logger.info("Stopped")


if __name__ == "__main__":
    main()