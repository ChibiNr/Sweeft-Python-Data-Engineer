from pydantic import BaseModel, Field, validator
from typing import Dict, Optional
from datetime import datetime


class DailyStockData(BaseModel):
    open: float = Field(..., alias="1. open", gt=0)
    high: float = Field(..., alias="2. high", gt=0)
    low: float = Field(..., alias="3. low", gt=0)
    close: float = Field(..., alias="4. close", gt=0)
    volume: int = Field(..., alias="5. volume", ge=0)
    
    class Config:
        populate_by_name = True
    
    @validator('high')
    def high_must_be_highest(cls, v, values):
        if 'low' in values and v < values['low']:
            raise ValueError('High price > low price')
        return v


class TimeSeriesDaily(BaseModel):
    time_series: Dict[str, DailyStockData] = Field(..., alias="Time Series (Daily)")
    
    class Config:
        populate_by_name = True


class StockRecord(BaseModel):
    symbol: str
    date: str
    open_price: float
    high_price: float
    low_price: float
    close_price: float
    volume: int
    daily_change_percentage: float
    ext_time: datetime
    
    @validator('daily_change_percentage')
    def round_percentage(cls, v):
        return round(v, 2)