import yfinance as yf
import requests
import pandas as pd
import streamlit as st
from typing import Dict, List, Optional, Any
import time
from datetime import datetime, timedelta
from config import Config
import numpy as np

class DataFetcher:
    """Consolidated data fetcher that tries multiple sources for reliability"""
    
    def __init__(self):
        self.fmp_key = Config.FMP_API_KEY
        self.alpha_vantage_key = Config.ALPHA_VANTAGE_API_KEY
        self.request_counts = {'fmp': 0, 'alpha_vantage': 0}
    
    def safe_number(self, value, default=0):
        """Safely convert value to number"""
        try:
            if value is None:
                return default
            return float(value)
        except (ValueError, TypeError):
            return default
    
    def get_stock_price_yfinance(self, symbol: str) -> Optional[Dict[str, Any]]:
        """Get current stock price and basic info using yfinance"""
        try:
            stock = yf.Ticker(symbol)
            
            # Get current price from recent data
            hist = stock.history(period="2d", interval="1m")
            
            if hist.empty:
                return None
            
            current_price = self.safe_number(hist['Close'].iloc[-1])
            prev_close = self.safe_number(hist['Close'].iloc[0])
            change = current_price - prev_close
            change_percent = (change / prev_close) * 100 if prev_close > 0 else 0
            
            # Get additional info
            info = stock.info
            
            return {
                'symbol': symbol,
                'current_price': round(current_price, 2),
                'previous_close': round(prev_close, 2),
                'change': round(change, 2),
                'change_percent': round(change_percent, 2),
                'volume': self.safe_number(hist['Volume'].iloc[-1] if not hist['Volume'].empty else 0),
                'market_cap': self.safe_number(info.get('marketCap', 0)),
                'name': info.get('longName', info.get('shortName', symbol)),
                'sector': info.get('sector', ''),
                'industry': info.get('industry', ''),
                'currency': info.get('currency', 'USD'),
                'source': 'yfinance'
            }
            
        except Exception as e:
            st.warning(f"yfinance price fetch error for {symbol}: {e}")
            return None
    
    def get_historical_data_yfinance(self, symbol: str, period: str = "1y") -> Optional[pd.DataFrame]:
        """Get historical price data using yfinance"""
        try:
            stock = yf.Ticker(symbol)
            hist = stock.history(period=period)
            
            if not hist.empty:
                return hist
                
        except Exception as e:
            st.warning(f"yfinance historical data error for {symbol}: {e}")
        
        return None
    
    def get_financial_data_fmp(self, symbol: str, data_type: str) -> Optional[Any]:
        """Get financial data from FMP API"""
        if not self.fmp_key:
            return None
            
        if self.request_counts['fmp'] >= Config.FMP_DAILY_LIMIT:
            st.warning("FMP daily limit reached")
            return None
        
        endpoints = {
            'profile': f"profile/{symbol}",
            'income_statement': f"income-statement/{symbol}?limit=5",
            'balance_sheet': f"balance-sheet-statement/{symbol}?limit=5", 
            'cash_flow': f"cash-flow-statement/{symbol}?limit=5",
            'key_metrics': f"key-metrics/{symbol}?limit=5",
            'ratios': f"ratios/{symbol}?limit=5",
            'dcf': f"discounted-cash-flow/{symbol}"
        }
        
        if data_type not in endpoints:
            return None
        
        try:
            url = f"{Config.FMP_BASE_URL}/{endpoints[data_type]}&apikey={self.fmp_key}"
            response = requests.get(url, timeout=10)
            self.request_counts['fmp'] += 1
            
            if response.status_code == 200:
                return response.json()
            else:
                st.warning(f"FMP API error: {response.status_code}")
                return None
                
        except Exception as e:
            st.warning(f"FMP API request failed: {e}")
            return None
    
    def get_financial_data_alpha_vantage(self, symbol: str, data_type: str) -> Optional[Any]:
        """Get financial data from Alpha Vantage API"""
        if not self.alpha_vantage_key:
            return None
            
        if self.request_counts['alpha_vantage'] >= Config.ALPHA_VANTAGE_DAILY_LIMIT:
            st.warning("Alpha Vantage daily limit reached")
            return None
        
        functions = {
            'overview': 'OVERVIEW',
            'income_statement': 'INCOME_STATEMENT',
            'balance_sheet': 'BALANCE_SHEET',
            'cash_flow': 'CASH_FLOW'
        }
        
        if data_type not in functions:
            return None
        
        try:
            url = f"{Config.ALPHA_VANTAGE_BASE_URL}"
            params = {
                'function': functions[data_type],
                'symbol': symbol,
                'apikey': self.alpha_vantage_key
            }
            
            response = requests.get(url, params=params, timeout=15)
            self.request_counts['alpha_vantage'] += 1
            
            if response.status_code == 200:
                return response.json()
            else:
                return None
                
        except Exception as e:
            st.warning(f"Alpha Vantage API request failed: {e}")
            return None
    
    def get_comprehensive_stock_data(self, symbol: str) -> Dict[str, Any]:
        """Get comprehensive stock data from multiple sources"""
        
        data = {
            'symbol': symbol,
            'current_price': None,
            'profile': None,
            'financial_statements': {
                'income': None,
                'balance_sheet': None,
                'cash_flow': None
            },
            'ratios': None,
            'key_metrics': None,
            'historical_prices': None,
            'sources_used': [],
            'api_calls_made': 0
        }
        
        # Step 1: Get current price data
        st.write("Fetching current price data...")
        price_data = self.get_stock_price_yfinance(symbol)
        if price_data:
            data['current_price'] = price_data
            data['sources_used'].append('yfinance (price)')
        
        # Step 2: Get historical price data
        st.write("Fetching historical price data...")
        hist_data = self.get_historical_data_yfinance(symbol, period="1y")
        if hist_data is not None:
            data['historical_prices'] = hist_data
            data['sources_used'].append('yfinance (historical)')
        
        # Step 3: Try FMP for fundamental data
        if self.fmp_key and self.request_counts['fmp'] < Config.FMP_DAILY_LIMIT:
            st.write("Fetching company profile and fundamentals from FMP...")
            
            # Company profile
            profile = self.get_financial_data_fmp(symbol, 'profile')
            if profile:
                data['profile'] = profile
                data['sources_used'].append('FMP (profile)')
            
            # Financial statements
            st.write("Fetching financial statements...")
            income_stmt = self.get_financial_data_fmp(symbol, 'income_statement')
            if income_stmt:
                data['financial_statements']['income'] = income_stmt
                data['sources_used'].append('FMP (income)')
            
            balance_sheet = self.get_financial_data_fmp(symbol, 'balance_sheet')
            if balance_sheet:
                data['financial_statements']['balance_sheet'] = balance_sheet
                data['sources_used'].append('FMP (balance)')
            
            cash_flow = self.get_financial_data_fmp(symbol, 'cash_flow')
            if cash_flow:
                data['financial_statements']['cash_flow'] = cash_flow
                data['sources_used'].append('FMP (cash flow)')
            
            # Ratios and metrics
            st.write("Fetching ratios and key metrics...")
            ratios = self.get_financial_data_fmp(symbol, 'ratios')
            if ratios:
                data['ratios'] = ratios
                data['sources_used'].append('FMP (ratios)')
            
            key_metrics = self.get_financial_data_fmp(symbol, 'key_metrics')
            if key_metrics:
                data['key_metrics'] = key_metrics
                data['sources_used'].append('FMP (key metrics)')
        
        # Step 4: Backup with Alpha Vantage if needed
        missing_fundamentals = not any([
            data['profile'],
            data['financial_statements']['income'],
            data['financial_statements']['balance_sheet']
        ])
        
        if missing_fundamentals and self.alpha_vantage_key and self.request_counts['alpha_vantage'] < Config.ALPHA_VANTAGE_DAILY_LIMIT:
            st.write("Using Alpha Vantage as backup source...")
            
            if not data['profile']:
                overview = self.get_financial_data_alpha_vantage(symbol, 'overview')
                if overview:
                    data['profile'] = self.convert_alpha_vantage_overview(overview)
                    data['sources_used'].append('Alpha Vantage (overview)')
            
            if not data['financial_statements']['income']:
                income = self.get_financial_data_alpha_vantage(symbol, 'income_statement')
                if income:
                    data['financial_statements']['income'] = self.convert_alpha_vantage_income(income)
                    data['sources_used'].append('Alpha Vantage (income)')
        
        # Update API call counts
        data['api_calls_made'] = self.request_counts['fmp'] + self.request_counts['alpha_vantage']
        
        return data
    
    def convert_alpha_vantage_overview(self, av_overview: Dict) -> List[Dict]:
        """Convert Alpha Vantage overview to FMP-like format"""
        try:
            return [{
                'companyName': av_overview.get('Name', ''),
                'sector': av_overview.get('Sector', ''),
                'industry': av_overview.get('Industry', ''),
                'description': av_overview.get('Description', ''),
                'mktCap': self.safe_number(av_overview.get('MarketCapitalization', 0)),
                'fullTimeEmployees': av_overview.get('FullTimeEmployees', ''),
                'peRatio': self.safe_number(av_overview.get('PERatio', 0)),
                'pbRatio': self.safe_number(av_overview.get('PriceToBookRatio', 0)),
                'roe': self.safe_number(av_overview.get('ReturnOnEquityTTM', 0)),
            }]
        except:
            return [{}]
    
    def convert_alpha_vantage_income(self, av_income: Dict) -> List[Dict]:
        """Convert Alpha Vantage income statement to FMP-like format"""
        try:
            annual_reports = av_income.get('annualReports', [])
            converted = []
            
            for report in annual_reports[:5]:
                converted.append({
                    'date': report.get('fiscalDateEnding', ''),
                    'calendarYear': report.get('fiscalDateEnding', '')[:4],
                    'revenue': self.safe_number(report.get('totalRevenue', 0)),
                    'operatingIncome': self.safe_number(report.get('operatingIncome', 0)),
                    'netIncome': self.safe_number(report.get('netIncome', 0)),
                    'grossProfit': self.safe_number(report.get('grossProfit', 0)),
                    'eps': self.safe_number(report.get('reportedEPS', 0))
                })
            
            return converted
        except:
            return []
    
    def get_market_data_summary(self, symbols: List[str]) -> Dict[str, Any]:
        """Get market data summary for multiple symbols"""
        summary = {
            'symbols_processed': 0,
            'successful_fetches': 0,
            'failed_fetches': [],
            'market_overview': {},
            'api_usage': self.request_counts.copy()
        }
        
        market_data = {}
        
        for symbol in symbols[:5]:  # Limit to 5 symbols
            try:
                st.write(f"Processing {symbol}...")
                stock_data = self.get_comprehensive_stock_data(symbol)
                
                if stock_data['current_price']:
                    market_data[symbol] = stock_data
                    summary['successful_fetches'] += 1
                else:
                    summary['failed_fetches'].append(symbol)
                
                summary['symbols_processed'] += 1
                
                # Small delay to avoid rate limiting
                time.sleep(0.5)
                
            except Exception as e:
                st.error(f"Error processing {symbol}: {e}")
                summary['failed_fetches'].append(symbol)
        
        summary['market_overview'] = market_data
        summary['api_usage'] = self.request_counts.copy()
        
        return summary
    
    def validate_data_completeness(self, stock_data: Dict[str, Any]) -> Dict[str, Any]:
        """Validate the completeness of fetched data"""
        completeness = {
            'overall_score': 0,
            'current_price': bool(stock_data.get('current_price')),
            'profile': bool(stock_data.get('profile')),
            'financial_statements': {
                'income': bool(stock_data.get('financial_statements', {}).get('income')),
                'balance_sheet': bool(stock_data.get('financial_statements', {}).get('balance_sheet')),
                'cash_flow': bool(stock_data.get('financial_statements', {}).get('cash_flow'))
            },
            'ratios': bool(stock_data.get('ratios')),
            'historical_prices': bool(stock_data.get('historical_prices') is not None),
            'sources_used': stock_data.get('sources_used', []),
            'recommendations': []
        }
        
        # Calculate overall completeness score
        score = 0
        max_score = 7
        
        if completeness['current_price']:
            score += 1
        if completeness['profile']:
            score += 1
        if completeness['financial_statements']['income']:
            score += 1
        if completeness['financial_statements']['balance_sheet']:
            score += 1
        if completeness['financial_statements']['cash_flow']:
            score += 1
        if completeness['ratios']:
            score += 1
        if completeness['historical_prices']:
            score += 1
        
        completeness['overall_score'] = round((score / max_score) * 100, 1)
        
        # Generate recommendations
        if completeness['overall_score'] >= 80:
            completeness['recommendations'].append("Excellent data coverage - comprehensive analysis possible")
        elif completeness['overall_score'] >= 60:
            completeness['recommendations'].append("Good data coverage - most analyses can be performed")
        elif completeness['overall_score'] >= 40:
            completeness['recommendations'].append("Moderate data coverage - basic analysis possible")
        else:
            completeness['recommendations'].append("Limited data coverage - consider manual data entry")
        
        if not completeness['current_price']:
            completeness['recommendations'].append("Current price data missing - check symbol format")
        
        if not any(completeness['financial_statements'].values()):
            completeness['recommendations'].append("Financial statements missing - add FMP API key for complete analysis")
        
        if not completeness['ratios']:
            completeness['recommendations'].append("Pre-calculated ratios unavailable - will calculate manually")
        
        return completeness
    
    def get_api_usage_status(self) -> Dict[str, Any]:
        """Get current API usage status"""
        return {
            'fmp': {
                'used': self.request_counts['fmp'],
                'limit': Config.FMP_DAILY_LIMIT,
                'remaining': Config.FMP_DAILY_LIMIT - self.request_counts['fmp'],
                'percentage_used': round((self.request_counts['fmp'] / Config.FMP_DAILY_LIMIT) * 100, 1)
            },
            'alpha_vantage': {
                'used': self.request_counts['alpha_vantage'],
                'limit': Config.ALPHA_VANTAGE_DAILY_LIMIT,
                'remaining': Config.ALPHA_VANTAGE_DAILY_LIMIT - self.request_counts['alpha_vantage'],
                'percentage_used': round((self.request_counts['alpha_vantage'] / Config.ALPHA_VANTAGE_DAILY_LIMIT) * 100, 1)
            }
        }