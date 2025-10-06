from sqlalchemy import create_engine, Column, Integer, String, Float, BigInteger, DateTime, Date, UniqueConstraint
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime
import logging
from config import DATABASE_URL
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)
Base = declarative_base()


class StockDailyData(Base):
    __tablename__ = 'stock_daily_data'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    symbol = Column(String(10), nullable=False)
    date = Column(Date, nullable=False)
    open_price = Column(Float, nullable=False)
    high_price = Column(Float, nullable=False)
    low_price = Column(Float, nullable=False)
    close_price = Column(Float, nullable=False)
    volume = Column(BigInteger, nullable=False)
    daily_change_percentage = Column(Float, nullable=False)
    ext_time = Column(DateTime, nullable=False, default=datetime.now)
    
    __table_args__ = (
        UniqueConstraint('symbol', 'date', name='unique_symbol_date'),
    )
    
    def __repr__(self):
        return f"<StockDailyData(symbol='{self.symbol}', date='{self.date}', close={self.close_price})>"


class DatabaseManager:
    def __init__(self, database_url=DATABASE_URL):
        self.engine = create_engine(database_url, echo=False)
        self.Session = sessionmaker(bind=self.engine)
        self.create_tables()
    
    def create_tables(self):
        Base.metadata.create_all(self.engine)
        logger.info("tables created")
    
    def insert_stock_data(self, stock_records):
        session = self.Session()
        inserted = 0
        skipped = 0
        
        try:
            for record in stock_records:
                try:
                    stock_data = StockDailyData(
                        symbol=record['symbol'],
                        date=datetime.strptime(record['date'], '%Y-%m-%d').date(),
                        open_price=record['open_price'],
                        high_price=record['high_price'],
                        low_price=record['low_price'],
                        close_price=record['close_price'],
                        volume=record['volume'],
                        daily_change_percentage=record['daily_change_percentage'],
                        ext_time=record['ext_time']
                    )
                    session.add(stock_data)
                    session.commit()
                    inserted += 1
                    logger.info(f"Inserted: {record['symbol']} - {record['date']}")
                except Exception as e:
                    session.rollback()
                    if "UNIQUE constraint failed" in str(e) or "duplicate key" in str(e).lower():
                        skipped += 1
                        logger.warning(f"Duplicate: {record['symbol']} - {record['date']}")
                    else:
                        logger.error(f"Error: {e}")
                        raise
            
            return inserted, skipped
        
        finally:
            session.close()
    
    def get_latest_date_for_symbol(self, symbol):
        session = self.Session()
        try:
            result = session.query(StockDailyData).filter_by(symbol=symbol).order_by(StockDailyData.date.desc()).first()
            return result.date if result else None
        finally:
            session.close()
    
    def get_all_records(self, limit=100):
        session = self.Session()
        try:
            return session.query(StockDailyData).order_by(StockDailyData.date.desc()).limit(limit).all()
        finally:
            session.close()