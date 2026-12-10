import pandas as pd
import numpy as np

class AdvancedSafetyEngineV4:
    def __init__(self, vol_threshold=0.04, rsi_overbought=70, rsi_oversold=30, min_data_points=40):
        self.vol_threshold = vol_threshold
        self.rsi_overbought = rsi_overbought
        self.rsi_oversold = rsi_oversold
        self.min_data_points = min_data_points

    def calculate_rsi(self, prices, period=14):
        if len(prices) < period + 1: return 50.0
        delta = np.diff(prices)
        gain = np.where(delta > 0, delta, 0)
        loss = np.where(delta < 0, -delta, 0)
        avg_gain = np.mean(gain[-period:])
        avg_loss = np.mean(loss[-period:])
        if avg_loss < 1e-9: return 100.0
        rs = avg_gain / avg_loss
        return np.clip(100 - (100 / (1 + rs)), 0, 100)

    def analyze_stock(self, stock_data):
        prices = np.array(stock_data['prices'])
        volumes = np.array(stock_data['volumes'])
        news_timestamps = np.array(stock_data['news_timestamps'])
        price_timestamps = np.array(stock_data['price_timestamps'])
        
        if len(prices) < self.min_data_points:
            return {'score': 0, 'status': "INSUFFICIENT_DATA", 'reasons': ["데이터 부족"]}

        score = 100
        reasons = []
        returns = np.diff(prices) / prices[:-1]
        current_vol = np.std(returns[-10:]) if len(returns) >= 10 else 0
        ma20 = np.mean(prices[-20:])
        rsi = self.calculate_rsi(prices)
        
        if current_vol > self.vol_threshold:
            score -= 20
            reasons.append(f"높은 변동성 ({current_vol:.4f})")
        if prices[-1] < ma20:
            score -= 20
            reasons.append("하락 추세")
        if rsi > self.rsi_overbought:
            score -= 25
            reasons.append(f"과매수 (RSI: {rsi:.1f})")

        current_time = price_timestamps[-1]
        recent_news = [n for n in news_timestamps if (current_time - n[0]) < 3600]
        if recent_news:
            if volumes[-1] < np.mean(volumes[-10:]) * 2.0:
                score -= 30
                reasons.append("뉴스 대비 거래량 부족")

        status = "SAFE" if score >= 75 else "WATCH" if score >= 45 else "DANGER"
        return {'score': max(0, int(score)), 'status': status, 'reasons': reasons if reasons else ["안정적"]}
