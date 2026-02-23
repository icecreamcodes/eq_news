import pandas as pd
import numpy as np
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import streamlit as st
from typing import Dict, List, Optional, Any
from config import Config

class TechnicalAnalyzer:
    """Technical analysis module for price and volume analysis"""
    
    def __init__(self):
        self.thresholds = Config.FINANCIAL_THRESHOLDS
    
    def safe_number(self, value, default=0):
        """Safely convert value to number"""
        try:
            if value is None:
                return default
            return float(value)
        except (ValueError, TypeError):
            return default
    
    def calculate_moving_averages(self, df: pd.DataFrame) -> pd.DataFrame:
        """Calculate various moving averages"""
        if df is None or df.empty:
            return df
        
        # Simple Moving Averages
        df['SMA_5'] = df['Close'].rolling(window=5).mean()
        df['SMA_10'] = df['Close'].rolling(window=10).mean()
        df['SMA_20'] = df['Close'].rolling(window=20).mean()
        df['SMA_50'] = df['Close'].rolling(window=50).mean()
        df['SMA_200'] = df['Close'].rolling(window=200).mean()
        
        # Exponential Moving Averages
        df['EMA_12'] = df['Close'].ewm(span=12).mean()
        df['EMA_26'] = df['Close'].ewm(span=26).mean()
        df['EMA_50'] = df['Close'].ewm(span=50).mean()
        
        return df
    
    def calculate_rsi(self, df: pd.DataFrame, period: int = 14) -> pd.DataFrame:
        """Calculate Relative Strength Index"""
        if df is None or df.empty:
            return df
        
        delta = df['Close'].diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
        
        rs = gain / loss
        df['RSI'] = 100 - (100 / (1 + rs))
        
        return df
    
    def calculate_bollinger_bands(self, df: pd.DataFrame, period: int = 20, std_dev: int = 2) -> pd.DataFrame:
        """Calculate Bollinger Bands"""
        if df is None or df.empty:
            return df
        
        df['BB_Middle'] = df['Close'].rolling(window=period).mean()
        bb_std = df['Close'].rolling(window=period).std()
        df['BB_Upper'] = df['BB_Middle'] + (bb_std * std_dev)
        df['BB_Lower'] = df['BB_Middle'] - (bb_std * std_dev)
        df['BB_Width'] = df['BB_Upper'] - df['BB_Lower']
        df['BB_Position'] = (df['Close'] - df['BB_Lower']) / (df['BB_Upper'] - df['BB_Lower'])
        
        return df
    
    def calculate_macd(self, df: pd.DataFrame) -> pd.DataFrame:
        """Calculate MACD"""
        if df is None or df.empty:
            return df
        
        exp1 = df['Close'].ewm(span=12).mean()
        exp2 = df['Close'].ewm(span=26).mean()
        df['MACD'] = exp1 - exp2
        df['MACD_Signal'] = df['MACD'].ewm(span=9).mean()
        df['MACD_Histogram'] = df['MACD'] - df['MACD_Signal']
        
        return df
    
    def calculate_stochastic(self, df: pd.DataFrame, k_period: int = 14, d_period: int = 3) -> pd.DataFrame:
        """Calculate Stochastic Oscillator"""
        if df is None or df.empty:
            return df
        
        lowest_low = df['Low'].rolling(window=k_period).min()
        highest_high = df['High'].rolling(window=k_period).max()
        
        df['Stoch_K'] = 100 * ((df['Close'] - lowest_low) / (highest_high - lowest_low))
        df['Stoch_D'] = df['Stoch_K'].rolling(window=d_period).mean()
        
        return df
    
    def calculate_volume_indicators(self, df: pd.DataFrame) -> pd.DataFrame:
        """Calculate volume-based indicators"""
        if df is None or df.empty or 'Volume' not in df.columns:
            return df
        
        # Volume Moving Average
        df['Volume_SMA_20'] = df['Volume'].rolling(window=20).mean()
        
        # Volume Rate of Change
        df['Volume_ROC'] = df['Volume'].pct_change(periods=1) * 100
        
        # On Balance Volume
        df['OBV'] = 0
        for i in range(1, len(df)):
            if df['Close'].iloc[i] > df['Close'].iloc[i-1]:
                df.loc[df.index[i], 'OBV'] = df['OBV'].iloc[i-1] + df['Volume'].iloc[i]
            elif df['Close'].iloc[i] < df['Close'].iloc[i-1]:
                df.loc[df.index[i], 'OBV'] = df['OBV'].iloc[i-1] - df['Volume'].iloc[i]
            else:
                df.loc[df.index[i], 'OBV'] = df['OBV'].iloc[i-1]
        
        return df
    
    def calculate_support_resistance(self, df: pd.DataFrame, window: int = 20) -> Dict[str, float]:
        """Calculate support and resistance levels"""
        if df is None or df.empty:
            return {'support': 0, 'resistance': 0}
        
        # Use recent data for S&R calculation
        recent_data = df.tail(window * 2) if len(df) > window * 2 else df
        
        # Simple S&R based on recent highs and lows
        support = self.safe_number(recent_data['Low'].min())
        resistance = self.safe_number(recent_data['High'].max())
        
        # More sophisticated pivot point calculation
        pivot_highs = []
        pivot_lows = []
        
        for i in range(window, len(recent_data) - window):
            # Check if it's a pivot high
            if (recent_data['High'].iloc[i] > recent_data['High'].iloc[i-window:i].max() and
                recent_data['High'].iloc[i] > recent_data['High'].iloc[i+1:i+window+1].max()):
                pivot_highs.append(recent_data['High'].iloc[i])
            
            # Check if it's a pivot low
            if (recent_data['Low'].iloc[i] < recent_data['Low'].iloc[i-window:i].min() and
                recent_data['Low'].iloc[i] < recent_data['Low'].iloc[i+1:i+window+1].min()):
                pivot_lows.append(recent_data['Low'].iloc[i])
        
        # Use pivot points if available
        if pivot_highs:
            resistance = max(pivot_highs)
        if pivot_lows:
            support = min(pivot_lows)
        
        return {
            'support': round(support, 2),
            'resistance': round(resistance, 2),
            'support_strength': len(pivot_lows),
            'resistance_strength': len(pivot_highs)
        }
    
    def analyze_price_trends(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Comprehensive trend analysis"""
        if df is None or df.empty:
            return {}
        
        current_price = self.safe_number(df['Close'].iloc[-1])
        
        # Moving average analysis with safe handling
        sma_20 = self.safe_number(df['SMA_20'].iloc[-1] if not pd.isna(df['SMA_20'].iloc[-1]) else current_price)
        sma_50 = self.safe_number(df['SMA_50'].iloc[-1] if not pd.isna(df['SMA_50'].iloc[-1]) else current_price)
        sma_200 = self.safe_number(df['SMA_200'].iloc[-1] if not pd.isna(df['SMA_200'].iloc[-1]) else current_price)
        
        # Trend classification
        if current_price > sma_20 > sma_50 > sma_200:
            trend = "Strong Uptrend"
            trend_strength = 4
        elif current_price > sma_20 > sma_50:
            trend = "Uptrend"
            trend_strength = 3
        elif current_price > sma_20:
            trend = "Short-term Uptrend"
            trend_strength = 2
        elif current_price < sma_20 < sma_50 < sma_200:
            trend = "Strong Downtrend"
            trend_strength = -4
        elif current_price < sma_20 < sma_50:
            trend = "Downtrend"
            trend_strength = -3
        elif current_price < sma_20:
            trend = "Short-term Downtrend"
            trend_strength = -2
        else:
            trend = "Sideways/Consolidation"
            trend_strength = 0
        
        # Performance calculations with safe indexing
        performance_1w = 0
        performance_1m = 0
        performance_3m = 0
        
        if len(df) >= 5:
            price_5_days_ago = self.safe_number(df['Close'].iloc[-5])
            if price_5_days_ago > 0:
                performance_1w = ((current_price - price_5_days_ago) / price_5_days_ago) * 100
        
        if len(df) >= 20:
            price_20_days_ago = self.safe_number(df['Close'].iloc[-20])
            if price_20_days_ago > 0:
                performance_1m = ((current_price - price_20_days_ago) / price_20_days_ago) * 100
        
        if len(df) >= 60:
            price_60_days_ago = self.safe_number(df['Close'].iloc[-60])
            if price_60_days_ago > 0:
                performance_3m = ((current_price - price_60_days_ago) / price_60_days_ago) * 100
        
        # Volatility analysis
        returns = df['Close'].pct_change().dropna()
        volatility = self.safe_number(returns.std() * np.sqrt(252) * 100)
        
        # RSI analysis
        current_rsi = self.safe_number(df['RSI'].iloc[-1] if not pd.isna(df['RSI'].iloc[-1]) else 50)
        
        rsi_signal = "Neutral"
        if current_rsi > self.thresholds['overbought_rsi']:
            rsi_signal = "Overbought"
        elif current_rsi < self.thresholds['oversold_rsi']:
            rsi_signal = "Oversold"
        
        # MACD analysis
        macd_signal = "Neutral"
        if not pd.isna(df['MACD'].iloc[-1]) and not pd.isna(df['MACD_Signal'].iloc[-1]):
            if df['MACD'].iloc[-1] > df['MACD_Signal'].iloc[-1]:
                macd_signal = "Bullish"
            else:
                macd_signal = "Bearish"
        
        return {
            'current_price': current_price,
            'trend': trend,
            'trend_strength': trend_strength,
            'performance_1w': round(performance_1w, 2),
            'performance_1m': round(performance_1m, 2),
            'performance_3m': round(performance_3m, 2),
            'volatility': round(volatility, 2),
            'rsi': round(current_rsi, 1),
            'rsi_signal': rsi_signal,
            'macd_signal': macd_signal,
            'sma_20': round(sma_20, 2),
            'sma_50': round(sma_50, 2),
            'sma_200': round(sma_200, 2)
        }
    
    def get_trading_signals(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Generate trading signals based on technical indicators"""
        if df is None or df.empty:
            return {}
        
        signals = {
            'overall_signal': 'NEUTRAL',
            'signal_strength': 0,
            'individual_signals': [],
            'confidence': 0
        }
        
        signal_score = 0
        signal_count = 0
        
        # RSI Signal
        if not pd.isna(df['RSI'].iloc[-1]):
            rsi = self.safe_number(df['RSI'].iloc[-1])
            if rsi < 30:
                signals['individual_signals'].append({'indicator': 'RSI', 'signal': 'BUY', 'strength': 2})
                signal_score += 2
            elif rsi > 70:
                signals['individual_signals'].append({'indicator': 'RSI', 'signal': 'SELL', 'strength': -2})
                signal_score -= 2
            signal_count += 1
        
        # MACD Signal
        if (not pd.isna(df['MACD'].iloc[-1]) and not pd.isna(df['MACD_Signal'].iloc[-1]) and
            len(df) > 1 and not pd.isna(df['MACD'].iloc[-2]) and not pd.isna(df['MACD_Signal'].iloc[-2])):
            
            macd = self.safe_number(df['MACD'].iloc[-1])
            macd_signal = self.safe_number(df['MACD_Signal'].iloc[-1])
            macd_prev = self.safe_number(df['MACD'].iloc[-2])
            macd_signal_prev = self.safe_number(df['MACD_Signal'].iloc[-2])
            
            if macd > macd_signal and macd_prev <= macd_signal_prev:
                signals['individual_signals'].append({'indicator': 'MACD', 'signal': 'BUY', 'strength': 1})
                signal_score += 1
            elif macd < macd_signal and macd_prev >= macd_signal_prev:
                signals['individual_signals'].append({'indicator': 'MACD', 'signal': 'SELL', 'strength': -1})
                signal_score -= 1
            signal_count += 1
        
        # Moving Average Signal
        current_price = self.safe_number(df['Close'].iloc[-1])
        if not pd.isna(df['SMA_20'].iloc[-1]) and not pd.isna(df['SMA_50'].iloc[-1]):
            sma_20 = self.safe_number(df['SMA_20'].iloc[-1])
            sma_50 = self.safe_number(df['SMA_50'].iloc[-1])
            
            if current_price > sma_20 > sma_50:
                signals['individual_signals'].append({'indicator': 'MA Trend', 'signal': 'BUY', 'strength': 1})
                signal_score += 1
            elif current_price < sma_20 < sma_50:
                signals['individual_signals'].append({'indicator': 'MA Trend', 'signal': 'SELL', 'strength': -1})
                signal_score -= 1
            signal_count += 1
        
        # Bollinger Bands Signal
        if (not pd.isna(df['BB_Upper'].iloc[-1]) and not pd.isna(df['BB_Lower'].iloc[-1])):
            bb_upper = self.safe_number(df['BB_Upper'].iloc[-1])
            bb_lower = self.safe_number(df['BB_Lower'].iloc[-1])
            
            if current_price <= bb_lower:
                signals['individual_signals'].append({'indicator': 'Bollinger Bands', 'signal': 'BUY', 'strength': 1})
                signal_score += 1
            elif current_price >= bb_upper:
                signals['individual_signals'].append({'indicator': 'Bollinger Bands', 'signal': 'SELL', 'strength': -1})
                signal_score -= 1
            signal_count += 1
        
        # Overall signal determination
        if signal_count > 0:
            avg_score = signal_score / signal_count
            
            if avg_score >= 1:
                signals['overall_signal'] = 'STRONG BUY'
            elif avg_score >= 0.5:
                signals['overall_signal'] = 'BUY'
            elif avg_score <= -1:
                signals['overall_signal'] = 'STRONG SELL'
            elif avg_score <= -0.5:
                signals['overall_signal'] = 'SELL'
            else:
                signals['overall_signal'] = 'NEUTRAL'
            
            signals['signal_strength'] = round(avg_score, 2)
            signals['confidence'] = min(100, abs(avg_score) * 50)
        
        return signals
    
    def create_comprehensive_chart(self, df: pd.DataFrame, symbol: str, company_name: str = "") -> go.Figure:
        """Create comprehensive technical analysis chart"""
        if df is None or df.empty:
            return None
        
        # Create subplots
        fig = make_subplots(
            rows=4, cols=1,
            subplot_titles=(
                f'{company_name} ({symbol}) - Price & Volume',
                'MACD',
                'RSI',
                'Volume'
            ),
            vertical_spacing=0.05,
            row_heights=[0.5, 0.15, 0.15, 0.2]
        )
        
        # Candlestick chart with moving averages
        fig.add_trace(
            go.Candlestick(
                x=df.index,
                open=df['Open'],
                high=df['High'],
                low=df['Low'],
                close=df['Close'],
                name='Price',
                showlegend=False
            ),
            row=1, col=1
        )
        
        # Moving averages
        if 'SMA_20' in df.columns:
            fig.add_trace(
                go.Scatter(x=df.index, y=df['SMA_20'], name='SMA 20', 
                          line=dict(color='orange', width=1)),
                row=1, col=1
            )
        
        if 'SMA_50' in df.columns:
            fig.add_trace(
                go.Scatter(x=df.index, y=df['SMA_50'], name='SMA 50', 
                          line=dict(color='red', width=1)),
                row=1, col=1
            )
        
        # Bollinger Bands
        if 'BB_Upper' in df.columns and 'BB_Lower' in df.columns:
            fig.add_trace(
                go.Scatter(x=df.index, y=df['BB_Upper'], name='BB Upper', 
                          line=dict(color='gray', width=1, dash='dash')),
                row=1, col=1
            )
            fig.add_trace(
                go.Scatter(x=df.index, y=df['BB_Lower'], name='BB Lower', 
                          line=dict(color='gray', width=1, dash='dash'), 
                          fill='tonexty', fillcolor='rgba(128,128,128,0.1)'),
                row=1, col=1
            )
        
        # MACD
        if 'MACD' in df.columns and 'MACD_Signal' in df.columns:
            fig.add_trace(
                go.Scatter(x=df.index, y=df['MACD'], name='MACD', 
                          line=dict(color='blue', width=2)),
                row=2, col=1
            )
            fig.add_trace(
                go.Scatter(x=df.index, y=df['MACD_Signal'], name='MACD Signal', 
                          line=dict(color='red', width=1)),
                row=2, col=1
            )
            
            if 'MACD_Histogram' in df.columns:
                colors = ['green' if x >= 0 else 'red' for x in df['MACD_Histogram']]
                fig.add_trace(
                    go.Bar(x=df.index, y=df['MACD_Histogram'], name='MACD Histogram',
                           marker_color=colors, showlegend=False),
                    row=2, col=1
                )
        
        # RSI
        if 'RSI' in df.columns:
            fig.add_trace(
                go.Scatter(x=df.index, y=df['RSI'], name='RSI', 
                          line=dict(color='purple', width=2)),
                row=3, col=1
            )
            
            # RSI overbought/oversold lines
            fig.add_hline(y=70, line_dash="dash", line_color="red", row=3, col=1)
            fig.add_hline(y=30, line_dash="dash", line_color="green", row=3, col=1)
        
        # Volume
        if 'Volume' in df.columns:
            fig.add_trace(
                go.Bar(x=df.index, y=df['Volume'], name='Volume', 
                      marker_color='lightblue', showlegend=False),
                row=4, col=1
            )
            
            if 'Volume_SMA_20' in df.columns:
                fig.add_trace(
                    go.Scatter(x=df.index, y=df['Volume_SMA_20'], name='Vol SMA 20', 
                              line=dict(color='darkblue', width=1)),
                    row=4, col=1
                )
        
        # Update layout
        fig.update_layout(
            title=f'{company_name} ({symbol}) - Technical Analysis',
            height=800,
            showlegend=True,
            xaxis_rangeslider_visible=False,
            legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
        )
        
        return fig
    
    def process_historical_data(self, df: pd.DataFrame) -> pd.DataFrame:
        """Process historical data with all technical indicators"""
        if df is None or df.empty:
            return df
        
        # Calculate all indicators
        df = self.calculate_moving_averages(df)
        df = self.calculate_rsi(df)
        df = self.calculate_bollinger_bands(df)
        df = self.calculate_macd(df)
        df = self.calculate_stochastic(df)
        df = self.calculate_volume_indicators(df)
        
        return df