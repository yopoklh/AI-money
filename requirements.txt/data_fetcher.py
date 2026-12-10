import pandas as pd
import numpy as np
import yfinance as yf

class RealDataFetcher:
    def __init__(self, ticker_map=None):
        self.ticker_map = ticker_map if ticker_map else {}

    def fetch_all(self, symbol, period="60d"):
        try:
            ticker_symbol = self.ticker_map.get(symbol, symbol)
            ticker = yf.Ticker(ticker_symbol)
            df = ticker.history(period=period)
            if df.empty: return None
            
            prices = df['Close'].values
            volumes = df['Volume'].values
            timestamps = df.index.view(np.int64) // 10**9
            
            # 테스트를 위한 가짜 뉴스 데이터 (나중에 실제 API로 교체)
            news_timestamps = []
            news_scores = [0.0] * len(prices)
            if len(prices) > 20:
                idx = len(prices) // 2
                news_timestamps = [[float(timestamps[idx]), 0.8]]
                news_scores[idx] = 0.8

            return {
                'name': symbol, 
                'prices': prices.tolist(), 
                'volumes': volumes.tolist(),
                'price_timestamps': timestamps.tolist(), 
                'news_timestamps': news_timestamps,
                'news_scores': news_scores
            }
        except Exception as e:
            print(f"데이터 가져오기 에러: {e}")
            return None
