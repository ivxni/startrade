"""
pandas_ta Compatibility Layer
Simple fallback when pandas_ta is not available
Implements basic indicators manually
"""
import pandas as pd
import numpy as np


class TACompat:
    """Compatibility layer for pandas_ta - implements basic indicators"""
    
    @staticmethod
    def sma(close, length=20):
        """Simple Moving Average"""
        return close.rolling(window=length).mean()
    
    @staticmethod
    def ema(close, length=20):
        """Exponential Moving Average"""
        return close.ewm(span=length, adjust=False).mean()
    
    @staticmethod
    def rsi(close, length=14):
        """Relative Strength Index"""
        delta = close.diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=length).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=length).mean()
        rs = gain / loss
        rsi = 100 - (100 / (1 + rs))
        return rsi
    
    @staticmethod
    def macd(close, fast=12, slow=26, signal=9):
        """MACD"""
        ema_fast = close.ewm(span=fast, adjust=False).mean()
        ema_slow = close.ewm(span=slow, adjust=False).mean()
        macd_line = ema_fast - ema_slow
        signal_line = macd_line.ewm(span=signal, adjust=False).mean()
        histogram = macd_line - signal_line
        
        return pd.DataFrame({
            f'MACD_{fast}_{slow}_{signal}': macd_line,
            f'MACDs_{fast}_{slow}_{signal}': signal_line,
            f'MACDh_{fast}_{slow}_{signal}': histogram
        })
    
    @staticmethod
    def bbands(close, length=20, std=2):
        """Bollinger Bands"""
        middle = close.rolling(window=length).mean()
        std_dev = close.rolling(window=length).std()
        upper = middle + (std * std_dev)
        lower = middle - (std * std_dev)
        
        return pd.DataFrame({
            f'BBU_{length}_{std}': upper,
            f'BBM_{length}_{std}': middle,
            f'BBL_{length}_{std}': lower
        })
    
    @staticmethod
    def stoch(high, low, close, k=14, d=3):
        """Stochastic Oscillator"""
        lowest_low = low.rolling(window=k).min()
        highest_high = high.rolling(window=k).max()
        
        stoch_k = 100 * ((close - lowest_low) / (highest_high - lowest_low))
        stoch_d = stoch_k.rolling(window=d).mean()
        
        return pd.DataFrame({
            f'STOCHk_{k}_{d}_3': stoch_k,
            f'STOCHd_{k}_{d}_3': stoch_d
        })
    
    @staticmethod
    def adx(high, low, close, length=14):
        """Average Directional Index"""
        # Simplified ADX calculation
        tr1 = high - low
        tr2 = abs(high - close.shift())
        tr3 = abs(low - close.shift())
        tr = pd.concat([tr1, tr2, tr3], axis=1).max(axis=1)
        atr = tr.rolling(window=length).mean()
        
        # +DM and -DM
        high_diff = high.diff()
        low_diff = -low.diff()
        
        pos_dm = high_diff.where((high_diff > low_diff) & (high_diff > 0), 0)
        neg_dm = low_diff.where((low_diff > high_diff) & (low_diff > 0), 0)
        
        pos_di = 100 * (pos_dm.rolling(window=length).mean() / atr)
        neg_di = 100 * (neg_dm.rolling(window=length).mean() / atr)
        
        dx = 100 * abs(pos_di - neg_di) / (pos_di + neg_di)
        adx = dx.rolling(window=length).mean()
        
        return pd.DataFrame({
            f'ADX_{length}': adx,
            f'DMP_{length}': pos_di,
            f'DMN_{length}': neg_di
        })
    
    @staticmethod
    def atr(high, low, close, length=14):
        """Average True Range"""
        tr1 = high - low
        tr2 = abs(high - close.shift())
        tr3 = abs(low - close.shift())
        tr = pd.concat([tr1, tr2, tr3], axis=1).max(axis=1)
        atr = tr.rolling(window=length).mean()
        return atr
    
    @staticmethod
    def cci(high, low, close, length=14):
        """Commodity Channel Index"""
        tp = (high + low + close) / 3
        sma = tp.rolling(window=length).mean()
        # Fix: Use raw=True for numpy array compatibility
        mad = tp.rolling(window=length).apply(lambda x: np.abs(x - np.mean(x)).mean(), raw=True)
        cci = (tp - sma) / (0.015 * mad)
        return cci
    
    @staticmethod
    def willr(high, low, close, length=14):
        """Williams %R"""
        highest_high = high.rolling(window=length).max()
        lowest_low = low.rolling(window=length).min()
        willr = -100 * ((highest_high - close) / (highest_high - lowest_low))
        return willr
    
    @staticmethod
    def roc(close, length=10):
        """Rate of Change"""
        roc = ((close - close.shift(length)) / close.shift(length)) * 100
        return roc
    
    @staticmethod
    def mfi(high, low, close, volume, length=14):
        """Money Flow Index"""
        tp = (high + low + close) / 3
        mf = tp * volume
        
        pos_mf = mf.where(tp > tp.shift(), 0)
        neg_mf = mf.where(tp < tp.shift(), 0)
        
        pos_mf_sum = pos_mf.rolling(window=length).sum()
        neg_mf_sum = neg_mf.rolling(window=length).sum()
        
        mfi = 100 - (100 / (1 + (pos_mf_sum / neg_mf_sum)))
        return mfi
    
    @staticmethod
    def obv(close, volume):
        """On Balance Volume"""
        obv = (np.sign(close.diff()) * volume).fillna(0).cumsum()
        return obv
    
    @staticmethod
    def vwap(high, low, close, volume):
        """Volume Weighted Average Price"""
        tp = (high + low + close) / 3
        vwap = (tp * volume).cumsum() / volume.cumsum()
        return vwap
    
    @staticmethod
    def true_range(high, low, close):
        """True Range"""
        tr1 = high - low
        tr2 = abs(high - close.shift())
        tr3 = abs(low - close.shift())
        tr = pd.concat([tr1, tr2, tr3], axis=1).max(axis=1)
        return tr
    
    @staticmethod
    def ad(high, low, close, volume):
        """Accumulation/Distribution"""
        clv = ((close - low) - (high - close)) / (high - low)
        clv = clv.fillna(0)
        ad = (clv * volume).cumsum()
        return ad
    
    @staticmethod
    def cmf(high, low, close, volume, length=20):
        """Chaikin Money Flow"""
        mfv = ((close - low) - (high - close)) / (high - low) * volume
        mfv = mfv.fillna(0)
        cmf = mfv.rolling(window=length).sum() / volume.rolling(window=length).sum()
        return cmf
    
    @staticmethod
    def mom(close, length=10):
        """Momentum"""
        return close.diff(length)
    
    @staticmethod
    def tsi(close, fast=13, slow=25):
        """True Strength Index"""
        pc = close.diff()
        double_smoothed_pc = pc.ewm(span=slow, adjust=False).mean().ewm(span=fast, adjust=False).mean()
        double_smoothed_abs_pc = abs(pc).ewm(span=slow, adjust=False).mean().ewm(span=fast, adjust=False).mean()
        tsi = 100 * (double_smoothed_pc / double_smoothed_abs_pc)
        return tsi
    
    @staticmethod
    def uo(high, low, close):
        """Ultimate Oscillator - simplified"""
        # Simplified version - returns dummy values for compatibility
        return pd.Series(50, index=close.index)  # Neutral value
    
    @staticmethod
    def ao(high, low):
        """Awesome Oscillator"""
        median = (high + low) / 2
        ao = median.rolling(window=5).mean() - median.rolling(window=34).mean()
        return ao
    
    @staticmethod
    def aroon(high, low, length=25):
        """Aroon Indicator"""
        aroon_up = high.rolling(window=length + 1).apply(
            lambda x: float(np.argmax(x)) / length * 100
        )
        aroon_down = low.rolling(window=length + 1).apply(
            lambda x: float(np.argmin(x)) / length * 100
        )
        
        return pd.DataFrame({
            f'AROONU_{length}': aroon_up,
            f'AROOND_{length}': aroon_down
        })
    
    # Dummy implementations for less critical indicators
    @staticmethod
    def ichimoku(high, low, close):
        """Ichimoku Cloud - simplified"""
        conv = (high.rolling(9).max() + low.rolling(9).min()) / 2
        base = (high.rolling(26).max() + low.rolling(26).min()) / 2
        span_a = (conv + base) / 2
        span_b = (high.rolling(52).max() + low.rolling(52).min()) / 2
        
        # Return tuple: (DataFrame, None) - compatible with pandas_ta format
        df_ichimoku = pd.DataFrame({
            'ITS_9': conv,
            'IKS_26': base,
            'ISA_9': span_a.shift(26),
            'ISB_26': span_b.shift(26)
        })
        return (df_ichimoku, None)
    
    @staticmethod
    def psar(high, low, close):
        """Parabolic SAR - simplified"""
        # Simplified PSAR - returns dummy values
        return pd.DataFrame({
            'PSARl_0.02_0.2': close * 0.98,  # Approximation
            'PSARs_0.02_0.2': close * 1.02
        })
    
    @staticmethod
    def supertrend(high, low, close, length=10, multiplier=3):
        """Supertrend - simplified"""
        atr = TACompat.atr(high, low, close, length)
        hl2 = (high + low) / 2
        
        upper_band = hl2 + (multiplier * atr)
        lower_band = hl2 - (multiplier * atr)
        
        return pd.DataFrame({
            f'SUPERT_{length}_{multiplier}': lower_band,  # Simplified
            f'SUPERTd_{length}_{multiplier}': 1  # Direction
        })
    
    @staticmethod
    def kc(high, low, close, length=20):
        """Keltner Channels"""
        middle = close.ewm(span=length, adjust=False).mean()
        atr = TACompat.atr(high, low, close, length)
        upper = middle + (2 * atr)
        lower = middle - (2 * atr)
        
        return pd.DataFrame({
            f'KCUe_{length}_2': upper,
            f'KCBe_{length}_2': middle,
            f'KCLe_{length}_2': lower
        })
    
    @staticmethod
    def donchian(high, low, length=20):
        """Donchian Channels"""
        upper = high.rolling(window=length).max()
        lower = low.rolling(window=length).min()
        middle = (upper + lower) / 2
        
        return pd.DataFrame({
            f'DCU_{length}_{length}': upper,
            f'DCM_{length}_{length}': middle,
            f'DCL_{length}_{length}': lower
        })
    
    @staticmethod
    def cdl_pattern(open, high, low, close):
        """Candlestick patterns - simplified"""
        # Returns empty DataFrame for compatibility
        return pd.DataFrame()


# Export as 'ta' for compatibility
ta_compat = TACompat()

