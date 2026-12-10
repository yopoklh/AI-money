import pandas as pd
import numpy as np

class PersonalInvestmentManager:
    def __init__(self, ticker_map=None):
        # 한국 종목을 영어 티커로 바꿔주는 지도
        self.ticker_map = ticker_map if ticker_map else {}
        self.watchlist = [] # 관심 종목 리스트

    def add_to_watchlist(self, symbol):
        if symbol not in self.watchlist:
            self.watchlist.append(symbol)
            return True
        return False

    def remove_from_watchlist(self, symbol):
        if symbol in self.watchlist:
            self.watchlist.remove(symbol)
            return True
        return False

    def get_watchlist(self):
        return self.watchlist
