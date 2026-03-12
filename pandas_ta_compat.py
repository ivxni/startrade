# -*- coding: utf-8 -*-
"""
Kompatibilitätsschicht für pandas_ta
Verwendet die 'ta' Bibliothek als Backend (kompatibel mit Python 3.11)
"""

import pandas as pd
import numpy as np
from ta import trend, momentum, volatility, volume


class PandasTACompat:
    """Wrapper für pandas_ta Funktionalität unter Verwendung der 'ta' Bibliothek"""
    
    @staticmethod
    def sma(close, length=20):
        """Simple Moving Average"""
        from ta.trend import SMAIndicator
        return SMAIndicator(close=close, window=length).sma_indicator()
    
    @staticmethod
    def ema(close, length=20):
        """Exponential Moving Average"""
        from ta.trend import EMAIndicator
        return EMAIndicator(close=close, window=length).ema_indicator()
    
    @staticmethod
    def wma(close, length=20):
        """Weighted Moving Average"""
        from ta.trend import WMAIndicator
        return WMAIndicator(close=close, window=length).wma()
    
    @staticmethod
    def rsi(close, length=14):
        """Relative Strength Index"""
        from ta.momentum import RSIIndicator
        return RSIIndicator(close=close, window=length).rsi()
    
    @staticmethod
    def bbands(close, length=20, std=2):
        """Bollinger Bands"""
        from ta.volatility import BollingerBands
        bb = BollingerBands(close=close, window=length, window_dev=std)
        # Format mit .0 für Kompatibilität mit pandas_ta
        std_str = str(float(std)) if '.' not in str(std) else str(std)
        return pd.DataFrame({
            f'BBL_{length}_{std_str}': bb.bollinger_lband(),
            f'BBM_{length}_{std_str}': bb.bollinger_mavg(),
            f'BBU_{length}_{std_str}': bb.bollinger_hband(),
            f'BBB_{length}_{std_str}': bb.bollinger_wband(),
            f'BBP_{length}_{std_str}': bb.bollinger_pband()
        })
    
    @staticmethod
    def macd(close, fast=12, slow=26, signal=9):
        """MACD"""
        from ta.trend import MACD
        macd_obj = MACD(close=close, window_slow=slow, window_fast=fast, window_sign=signal)
        return pd.DataFrame({
            'MACD_' + str(fast) + '_' + str(slow) + '_' + str(signal): macd_obj.macd(),
            'MACDh_' + str(fast) + '_' + str(slow) + '_' + str(signal): macd_obj.macd_diff(),
            'MACDs_' + str(fast) + '_' + str(slow) + '_' + str(signal): macd_obj.macd_signal()
        })
    
    @staticmethod
    def stoch(high, low, close, k=14, d=3, smooth_k=3):
        """Stochastic Oscillator"""
        from ta.momentum import StochasticOscillator
        stoch_obj = StochasticOscillator(high=high, low=low, close=close, window=k, smooth_window=d)
        # Format mit 3 Parametern für Kompatibilität mit pandas_ta
        return pd.DataFrame({
            f'STOCHk_{k}_{d}_{smooth_k}': stoch_obj.stoch(),
            f'STOCHd_{k}_{d}_{smooth_k}': stoch_obj.stoch_signal()
        })
    
    @staticmethod
    def atr(high, low, close, length=14):
        """Average True Range"""
        from ta.volatility import AverageTrueRange
        return AverageTrueRange(high=high, low=low, close=close, window=length).average_true_range()
    
    @staticmethod
    def adx(high, low, close, length=14):
        """Average Directional Index"""
        from ta.trend import ADXIndicator
        adx_obj = ADXIndicator(high=high, low=low, close=close, window=length)
        # Return DataFrame mit allen ADX Komponenten
        return pd.DataFrame({
            f'ADX_{length}': adx_obj.adx(),
            f'DMP_{length}': adx_obj.adx_pos(),
            f'DMN_{length}': adx_obj.adx_neg()
        })
    
    @staticmethod
    def cci(high, low, close, length=20):
        """Commodity Channel Index"""
        from ta.trend import CCIIndicator
        return CCIIndicator(high=high, low=low, close=close, window=length).cci()
    
    @staticmethod
    def willr(high, low, close, length=14):
        """Williams %R"""
        from ta.momentum import WilliamsRIndicator
        return WilliamsRIndicator(high=high, low=low, close=close, lbp=length).williams_r()
    
    @staticmethod
    def roc(close, length=10):
        """Rate of Change"""
        from ta.momentum import ROCIndicator
        return ROCIndicator(close=close, window=length).roc()
    
    @staticmethod
    def mfi(high, low, close, volume, length=14):
        """Money Flow Index"""
        from ta.volume import MFIIndicator
        return MFIIndicator(high=high, low=low, close=close, volume=volume, window=length).money_flow_index()
    
    @staticmethod
    def obv(close, volume):
        """On-Balance Volume"""
        from ta.volume import OnBalanceVolumeIndicator
        return OnBalanceVolumeIndicator(close=close, volume=volume).on_balance_volume()
    
    @staticmethod
    def vwap(high, low, close, volume):
        """Volume Weighted Average Price"""
        from ta.volume import VolumeWeightedAveragePrice
        return VolumeWeightedAveragePrice(high=high, low=low, close=close, volume=volume).volume_weighted_average_price()
    
    @staticmethod
    def kc(high, low, close, length=20, scalar=2):
        """Keltner Channels"""
        from ta.volatility import KeltnerChannel
        kc_obj = KeltnerChannel(high=high, low=low, close=close, window=length, window_atr=length)
        return pd.DataFrame({
            'KCLe_' + str(length) + '_' + str(scalar): kc_obj.keltner_channel_lband(),
            'KCBe_' + str(length) + '_' + str(scalar): kc_obj.keltner_channel_mband(),
            'KCUe_' + str(length) + '_' + str(scalar): kc_obj.keltner_channel_hband()
        })
    
    @staticmethod
    def psar(high, low, close=None, af=0.02, max_af=0.2):
        """Parabolic SAR"""
        from ta.trend import PSARIndicator
        psar_obj = PSARIndicator(high=high, low=low, close=close if close is not None else (high + low) / 2)
        # Format mit af und max_af für Kompatibilität
        return pd.DataFrame({
            f'PSARl_{af}_{max_af}': psar_obj.psar_down(),
            f'PSARs_{af}_{max_af}': psar_obj.psar_up(),
            f'PSARaf_{af}_{max_af}': psar_obj.psar_down_indicator() * af,
            f'PSARr_{af}_{max_af}': psar_obj.psar()
        })
    
    @staticmethod
    def supertrend(high, low, close, length=7, multiplier=3):
        """Supertrend"""
        from ta.volatility import AverageTrueRange
        atr = AverageTrueRange(high=high, low=low, close=close, window=length).average_true_range()
        hl_avg = (high + low) / 2
        upper_band = hl_avg + (multiplier * atr)
        lower_band = hl_avg - (multiplier * atr)
        
        supertrend = pd.Series(index=close.index, dtype=float)
        direction = pd.Series(index=close.index, dtype=int)
        
        for i in range(length, len(close)):
            if close.iloc[i] > upper_band.iloc[i-1]:
                supertrend.iloc[i] = lower_band.iloc[i]
                direction.iloc[i] = 1
            elif close.iloc[i] < lower_band.iloc[i-1]:
                supertrend.iloc[i] = upper_band.iloc[i]
                direction.iloc[i] = -1
            else:
                supertrend.iloc[i] = supertrend.iloc[i-1]
                direction.iloc[i] = direction.iloc[i-1]
        
        # Format mit .0 für Kompatibilität mit pandas_ta
        mult_str = str(float(multiplier)) if '.' not in str(multiplier) else str(multiplier)
        return pd.DataFrame({
            f'SUPERT_{length}_{mult_str}': supertrend,
            f'SUPERTd_{length}_{mult_str}': direction,
            f'SUPERTl_{length}_{mult_str}': lower_band,
            f'SUPERTs_{length}_{mult_str}': upper_band
        })
    
    @staticmethod
    def ichimoku(high, low, close, tenkan=9, kijun=26, senkou=52):
        """Ichimoku Cloud"""
        from ta.trend import IchimokuIndicator
        ichimoku_obj = IchimokuIndicator(high=high, low=low, window1=tenkan, window2=kijun, window3=senkou)
        return [pd.DataFrame({
            'ISA_' + str(tenkan): ichimoku_obj.ichimoku_a(),
            'ISB_' + str(kijun): ichimoku_obj.ichimoku_b(),
            'ITS_' + str(tenkan): ichimoku_obj.ichimoku_base_line(),
            'IKS_' + str(kijun): ichimoku_obj.ichimoku_conversion_line(),
            'ICS_' + str(senkou): (ichimoku_obj.ichimoku_a() + ichimoku_obj.ichimoku_b()) / 2
        })]
    
    @staticmethod
    def donchian(high, low, length=20, offset=None):
        """Donchian Channels"""
        from ta.volatility import DonchianChannel
        dc_obj = DonchianChannel(high=high, low=low, close=(high+low)/2, window=length)
        # Format mit doppeltem length für Kompatibilität mit pandas_ta
        return pd.DataFrame({
            f'DCL_{length}_{length}': dc_obj.donchian_channel_lband(),
            f'DCM_{length}_{length}': dc_obj.donchian_channel_mband(),
            f'DCU_{length}_{length}': dc_obj.donchian_channel_hband(),
            f'DCW_{length}_{length}': dc_obj.donchian_channel_wband()
        })
    
    @staticmethod
    def ad(high, low, close, volume):
        """Accumulation/Distribution Line"""
        from ta.volume import AccDistIndexIndicator
        return AccDistIndexIndicator(high=high, low=low, close=close, volume=volume).acc_dist_index()
    
    @staticmethod
    def cmf(high, low, close, volume, length=20):
        """Chaikin Money Flow"""
        from ta.volume import ChaikinMoneyFlowIndicator
        return ChaikinMoneyFlowIndicator(high=high, low=low, close=close, volume=volume, window=length).chaikin_money_flow()
    
    @staticmethod
    def true_range(high, low, close):
        """True Range"""
        tr1 = high - low
        tr2 = abs(high - close.shift(1))
        tr3 = abs(low - close.shift(1))
        return pd.concat([tr1, tr2, tr3], axis=1).max(axis=1)
    
    @staticmethod
    def mom(close, length=10):
        """Momentum"""
        return close.diff(length)
    
    @staticmethod
    def tsi(close, fast=13, slow=25):
        """True Strength Index"""
        from ta.momentum import TSIIndicator
        return TSIIndicator(close=close, window_slow=slow, window_fast=fast).tsi()
    
    @staticmethod
    def uo(high, low, close, s=7, m=14, l=28):
        """Ultimate Oscillator"""
        from ta.momentum import UltimateOscillator
        return UltimateOscillator(high=high, low=low, close=close, window1=s, window2=m, window3=l).ultimate_oscillator()
    
    @staticmethod
    def ao(high, low, fast=5, slow=34):
        """Awesome Oscillator"""
        from ta.momentum import AwesomeOscillatorIndicator
        return AwesomeOscillatorIndicator(high=high, low=low, window1=fast, window2=slow).awesome_oscillator()
    
    @staticmethod
    def aroon(high, low, length=25):
        """Aroon Indicator"""
        from ta.trend import AroonIndicator
        aroon_obj = AroonIndicator(high=high, low=low, window=length)
        return pd.DataFrame({
            'AROONU_' + str(length): aroon_obj.aroon_up(),
            'AROOND_' + str(length): aroon_obj.aroon_down(),
            'AROONOSC_' + str(length): aroon_obj.aroon_indicator()
        })
    
    @staticmethod
    def cdl_pattern(open, high, low, close):
        """Candlestick Patterns - Returns None (nicht verfügbar in ta library)"""
        return None


# Erstelle globales Objekt
ta_compat = PandasTACompat()

