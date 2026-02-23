import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

class Config:
    """Configuration class for API keys and settings"""
    
    # API Keys
    GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
    FMP_API_KEY = os.getenv("FMP_API_KEY")  # Financial Modeling Prep API
    ALPHA_VANTAGE_API_KEY = os.getenv("ALPHA_VANTAGE_API_KEY")
    FINNHUB_API_KEY = os.getenv("FINNHUB_API_KEY")
    
    # FMP API Configuration
    FMP_BASE_URL = "https://financialmodelingprep.com/api/v3"
    FMP_DAILY_LIMIT = 250
    
    # Alpha Vantage Configuration
    ALPHA_VANTAGE_BASE_URL = "https://www.alphavantage.co/query"
    ALPHA_VANTAGE_DAILY_LIMIT = 25
    
    # RSS News Feeds
    RSS_FEEDS = {
        'Reuters Business': 'https://feeds.reuters.com/reuters/businessNews',
        'Yahoo Finance': 'https://feeds.reuters.com/reuters/companyNews',
        'Economic Times Markets': 'https://economictimes.indiatimes.com/markets/rssfeeds/1977021501.cms',
        'Business Standard Markets': 'https://www.business-standard.com/rss/markets.rss',
        'Moneycontrol Markets': 'https://www.moneycontrol.com/rss/business.xml'
    }
    
    # Backup RSS Feeds
    BACKUP_RSS_FEEDS = {
        'Financial Express': 'https://www.financialexpress.com/market/rss',
        'Live Mint Markets': 'https://www.livemint.com/rss/markets'
    }
    
    # Common Stock Exchanges
    EXCHANGES = {
        'US': '',  # No suffix for US stocks
        'NSE': '.NS',  # National Stock Exchange (India)
        'BSE': '.BO',  # Bombay Stock Exchange (India)
        'LSE': '.L',   # London Stock Exchange
        'TSE': '.T',   # Tokyo Stock Exchange
    }
    
    # Commodity Tickers
    COMMODITY_TICKERS = {
        'gold': 'GC=F',
        'silver': 'SI=F',
        'oil': 'CL=F',
        'crude oil': 'CL=F',
        'bitcoin': 'BTC-USD',
        'ethereum': 'ETH-USD',
        'copper': 'HG=F',
        'natural gas': 'NG=F'
    }
    
    # Financial Thresholds for Analysis
    FINANCIAL_THRESHOLDS = {
        'good_roe': 15.0,  # ROE above 15% is generally good
        'good_debt_to_equity': 2.0,  # D/E below 2.0 is generally acceptable
        'good_current_ratio': 1.5,  # Current ratio above 1.5 is good
        'good_operating_margin': 15.0,  # Operating margin above 15% is good
        'overbought_rsi': 70,
        'oversold_rsi': 30
    }
    
    @classmethod
    def validate_keys(cls):
        """Validate that required API keys are present"""
        missing_keys = []
        
        if not cls.GEMINI_API_KEY:
            missing_keys.append("GEMINI_API_KEY")
        
        if not cls.FMP_API_KEY:
            missing_keys.append("FMP_API_KEY (recommended for comprehensive analysis)")
            
        return missing_keys
    
    @classmethod
    def get_fmp_url(cls, endpoint, params=None):
        """Generate FMP API URL with API key"""
        if not cls.FMP_API_KEY:
            return None
            
        url = f"{cls.FMP_BASE_URL}/{endpoint}?apikey={cls.FMP_API_KEY}"
        
        if params:
            for key, value in params.items():
                url += f"&{key}={value}"
                
        return url