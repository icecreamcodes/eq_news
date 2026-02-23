import requests
import pandas as pd
import streamlit as st
from config import Config
from typing import Dict, List, Optional, Any
import time
from datetime import datetime

class FMPAnalyzer:
    """Financial Modeling Prep API analyzer for comprehensive financial analysis"""
    
    def __init__(self):
        self.base_url = Config.FMP_BASE_URL
        self.api_key = Config.FMP_API_KEY
        self.request_count = 0
        self.daily_limit = Config.FMP_DAILY_LIMIT
    
    def _safe_number(self, value, default=0):
        """Safely convert value to number for formatting"""
        try:
            if value is None:
                return default
            return float(value)
        except (ValueError, TypeError):
            return default
    
    def _safe_format_currency(self, amount, currency="$"):
        """Safely format currency amounts"""
        try:
            amount_value = self._safe_number(amount, 0)
            if abs(amount_value) >= 1_000_000_000:
                return f"{currency}{amount_value/1_000_000_000:.1f}B"
            elif abs(amount_value) >= 1_000_000:
                return f"{currency}{amount_value/1_000_000:.1f}M"
            elif abs(amount_value) >= 1_000:
                return f"{currency}{amount_value/1_000:.1f}K"
            else:
                return f"{currency}{amount_value:,.0f}"
        except:
            return f"{currency}--"
        
    def _make_request(self, endpoint: str, params: Dict = None) -> Optional[Dict]:
        """Make API request to FMP with error handling and rate limiting"""
        if not self.api_key:
            st.warning("FMP API key not configured. Please add FMP_API_KEY to your .env file")
            return None
            
        if self.request_count >= self.daily_limit:
            st.error(f"Daily FMP API limit ({self.daily_limit}) reached. Please try again tomorrow.")
            return None
        
        try:
            url = f"{self.base_url}/{endpoint}"
            request_params = {'apikey': self.api_key}
            
            if params:
                request_params.update(params)
            
            response = requests.get(url, params=request_params, timeout=10)
            self.request_count += 1
            
            if response.status_code == 200:
                data = response.json()
                return data
            else:
                st.error(f"FMP API error: {response.status_code}")
                return None
                
        except Exception as e:
            st.error(f"FMP API request failed: {str(e)[:100]}")
            return None
    
    def get_company_profile(self, symbol: str) -> Optional[Dict]:
        """Get comprehensive company profile including business model info"""
        return self._make_request(f"profile/{symbol}")
    
    def get_income_statement(self, symbol: str, limit: int = 5) -> Optional[List[Dict]]:
        """Get historical income statements"""
        return self._make_request(f"income-statement/{symbol}", {'limit': limit})
    
    def get_balance_sheet(self, symbol: str, limit: int = 5) -> Optional[List[Dict]]:
        """Get historical balance sheets"""
        return self._make_request(f"balance-sheet-statement/{symbol}", {'limit': limit})
    
    def get_cash_flow_statement(self, symbol: str, limit: int = 5) -> Optional[List[Dict]]:
        """Get historical cash flow statements"""
        return self._make_request(f"cash-flow-statement/{symbol}", {'limit': limit})
    
    def get_key_metrics(self, symbol: str, limit: int = 5) -> Optional[List[Dict]]:
        """Get pre-calculated key financial metrics including ratios"""
        return self._make_request(f"key-metrics/{symbol}", {'limit': limit})
    
    def get_financial_ratios(self, symbol: str, limit: int = 5) -> Optional[List[Dict]]:
        """Get comprehensive financial ratios"""
        return self._make_request(f"ratios/{symbol}", {'limit': limit})
    
    def analyze_company_business_model(self, symbol: str) -> Dict[str, Any]:
        """1. Company Business Model Analysis"""
        profile = self.get_company_profile(symbol)
        income_statements = self.get_income_statement(symbol, limit=3)
        
        analysis = {
            'company_name': '',
            'sector': '',
            'industry': '',
            'business_description': '',
            'revenue_streams': [],
            'market_cap': 0,
            'employee_count': 0,
            'founded': '',
            'analysis_summary': ''
        }
        
        if profile and len(profile) > 0:
            company_data = profile[0]
            analysis.update({
                'company_name': company_data.get('companyName', ''),
                'sector': company_data.get('sector', ''),
                'industry': company_data.get('industry', ''),
                'business_description': company_data.get('description', ''),
                'market_cap': self._safe_number(company_data.get('mktCap')),
                'employee_count': self._safe_number(company_data.get('fullTimeEmployees')),
                'founded': str(company_data.get('ipoDate', '')),
            })
        
        # Analyze revenue breakdown
        if income_statements:
            latest_income = income_statements[0]
            total_revenue = self._safe_number(latest_income.get('revenue'))
            
            segments = []
            for key, value in latest_income.items():
                if 'revenue' in key.lower() and key != 'revenue' and value:
                    segments.append({
                        'segment': key.replace('Revenue', '').replace('_', ' ').title(),
                        'amount': self._safe_number(value),
                        'percentage': round((self._safe_number(value) / total_revenue) * 100, 2) if total_revenue > 0 else 0
                    })
            
            analysis['revenue_streams'] = segments
        
        # Create business model summary with safe formatting
        if analysis['business_description']:
            summary = f"Business Model: {analysis['sector']} company in {analysis['industry']} industry. "
            if analysis['revenue_streams']:
                summary += f"Revenue diversified across {len(analysis['revenue_streams'])} segments. "
            
            market_cap = self._safe_number(analysis['market_cap'])
            if market_cap > 0:
                summary += f"Market cap: {self._safe_format_currency(market_cap)}. "
            
            employee_count = int(self._safe_number(analysis['employee_count']))
            if employee_count > 0:
                summary += f"Employees: {employee_count:,}."
            
            analysis['analysis_summary'] = summary
        
        return analysis
    
    def analyze_revenue_and_profit_trends(self, symbol: str) -> Dict[str, Any]:
        """2. Revenue and Profit Trend Analysis"""
        income_statements = self.get_income_statement(symbol, limit=5)
        
        analysis = {
            'revenue_trend': [],
            'profit_trend': [],
            'revenue_cagr': 0,
            'profit_cagr': 0,
            'revenue_growth_latest': 0,
            'profit_growth_latest': 0,
            'consistency_score': 0,
            'trend_analysis': ''
        }
        
        if not income_statements or len(income_statements) < 2:
            return analysis
        
        # Sort by date (most recent first)
        income_statements.sort(key=lambda x: x.get('date', ''), reverse=True)
        
        # Calculate year-over-year growth rates
        for i in range(len(income_statements) - 1):
            current = income_statements[i]
            previous = income_statements[i + 1]
            
            current_revenue = self._safe_number(current.get('revenue'))
            previous_revenue = self._safe_number(previous.get('revenue'), 1)
            revenue_growth = ((current_revenue - previous_revenue) / previous_revenue) * 100 if previous_revenue > 0 else 0
            
            current_profit = self._safe_number(current.get('netIncome'))
            previous_profit = self._safe_number(previous.get('netIncome'), 1)
            profit_growth = ((current_profit - previous_profit) / abs(previous_profit)) * 100 if previous_profit != 0 else 0
            
            analysis['revenue_trend'].append({
                'year': current.get('calendarYear', ''),
                'revenue': current_revenue,
                'revenue_growth': round(revenue_growth, 2)
            })
            
            analysis['profit_trend'].append({
                'year': current.get('calendarYear', ''),
                'profit': current_profit,
                'profit_growth': round(profit_growth, 2)
            })
        
        # Calculate latest growth rates
        if analysis['revenue_trend']:
            analysis['revenue_growth_latest'] = analysis['revenue_trend'][0]['revenue_growth']
            analysis['profit_growth_latest'] = analysis['profit_trend'][0]['profit_growth']
        
        # Calculate CAGR
        if len(income_statements) >= 3:
            years = len(income_statements) - 1
            latest_revenue = self._safe_number(income_statements[0].get('revenue'))
            oldest_revenue = self._safe_number(income_statements[-1].get('revenue'), 1)
            
            if oldest_revenue > 0 and latest_revenue > 0:
                analysis['revenue_cagr'] = round(((latest_revenue / oldest_revenue) ** (1/years) - 1) * 100, 2)
            
            latest_profit = self._safe_number(income_statements[0].get('netIncome'))
            oldest_profit = self._safe_number(income_statements[-1].get('netIncome'), 1)
            
            if oldest_profit > 0 and latest_profit > 0:
                analysis['profit_cagr'] = round(((abs(latest_profit) / abs(oldest_profit)) ** (1/years) - 1) * 100, 2)
        
        # Consistency score
        if len(analysis['revenue_trend']) > 2:
            revenue_growths = [item['revenue_growth'] for item in analysis['revenue_trend']]
            revenue_std = pd.Series(revenue_growths).std()
            analysis['consistency_score'] = max(0, 100 - revenue_std) if not pd.isna(revenue_std) else 0
        
        # Generate trend analysis
        trend_desc = []
        if analysis['revenue_growth_latest'] > 10:
            trend_desc.append("Strong revenue growth")
        elif analysis['revenue_growth_latest'] > 0:
            trend_desc.append("Positive revenue growth")
        else:
            trend_desc.append("Revenue declining")
        
        if analysis['profit_growth_latest'] > 15:
            trend_desc.append("excellent profit growth")
        elif analysis['profit_growth_latest'] > 0:
            trend_desc.append("improving profitability")
        else:
            trend_desc.append("profit pressures")
        
        cagr_value = self._safe_number(analysis['revenue_cagr'])
        analysis['trend_analysis'] = f"{', '.join(trend_desc)}. Revenue CAGR: {cagr_value:.1f}%"
        
        return analysis
    
    def analyze_operating_margins(self, symbol: str) -> Dict[str, Any]:
        """3. Operating Margins Analysis"""
        income_statements = self.get_income_statement(symbol, limit=5)
        
        analysis = {
            'operating_margins': [],
            'latest_operating_margin': 0,
            'average_margin': 0,
            'margin_trend': '',
            'margin_stability': 0,
            'analysis_summary': ''
        }
        
        if not income_statements:
            return analysis
        
        # Calculate operating margins for each year
        margins = []
        for statement in income_statements:
            revenue = self._safe_number(statement.get('revenue'))
            operating_income = self._safe_number(statement.get('operatingIncome'))
            
            if revenue > 0:
                margin = (operating_income / revenue) * 100
                margins.append({
                    'year': statement.get('calendarYear', ''),
                    'revenue': revenue,
                    'operating_income': operating_income,
                    'operating_margin': round(margin, 2)
                })
        
        analysis['operating_margins'] = sorted(margins, key=lambda x: x.get('year', ''), reverse=True)
        
        if margins:
            analysis['latest_operating_margin'] = margins[0]['operating_margin']
            analysis['average_margin'] = round(sum(m['operating_margin'] for m in margins) / len(margins), 2)
            
            # Trend analysis
            if len(margins) >= 2:
                recent_margin = margins[0]['operating_margin']
                older_margin = margins[-1]['operating_margin']
                
                if recent_margin > older_margin + 2:
                    analysis['margin_trend'] = 'Improving'
                elif recent_margin < older_margin - 2:
                    analysis['margin_trend'] = 'Declining'
                else:
                    analysis['margin_trend'] = 'Stable'
            
            # Margin stability
            margin_values = [m['operating_margin'] for m in margins]
            if len(margin_values) > 1:
                std_dev = pd.Series(margin_values).std()
                analysis['margin_stability'] = max(0, 100 - std_dev * 5) if not pd.isna(std_dev) else 0
        
        # Generate analysis summary
        latest_margin = self._safe_number(analysis['latest_operating_margin'])
        if latest_margin > 20:
            margin_quality = "Excellent"
        elif latest_margin > 15:
            margin_quality = "Good"
        elif latest_margin > 10:
            margin_quality = "Fair"
        else:
            margin_quality = "Poor"
        
        avg_margin = self._safe_number(analysis['average_margin'])
        analysis['analysis_summary'] = (
            f"{margin_quality} operating margin of {latest_margin:.1f}%. "
            f"Average: {avg_margin:.1f}%. Trend: {analysis['margin_trend']}."
        )
        
        return analysis
    
    def analyze_debt_levels(self, symbol: str) -> Dict[str, Any]:
        """4. Debt Levels Analysis"""
        balance_sheets = self.get_balance_sheet(symbol, limit=5)
        
        analysis = {
            'debt_to_equity_ratios': [],
            'latest_debt_to_equity': 0,
            'debt_trend': '',
            'total_debt': 0,
            'shareholders_equity': 0,
            'current_ratio': 0,
            'debt_risk_assessment': '',
            'analysis_summary': ''
        }
        
        if not balance_sheets:
            return analysis
        
        # Calculate debt ratios for each year
        debt_ratios = []
        for statement in balance_sheets:
            total_debt = self._safe_number(statement.get('totalDebt'))
            shareholders_equity = self._safe_number(statement.get('totalEquity') or statement.get('totalStockholdersEquity'), 1)
            current_assets = self._safe_number(statement.get('totalCurrentAssets'))
            current_liabilities = self._safe_number(statement.get('totalCurrentLiabilities'), 1)
            
            debt_to_equity = (total_debt / shareholders_equity) if shareholders_equity > 0 else 0
            current_ratio = current_assets / current_liabilities if current_liabilities > 0 else 0
            
            debt_ratios.append({
                'year': statement.get('calendarYear', ''),
                'total_debt': total_debt,
                'shareholders_equity': shareholders_equity,
                'debt_to_equity': round(debt_to_equity, 2),
                'current_ratio': round(current_ratio, 2)
            })
        
        analysis['debt_to_equity_ratios'] = sorted(debt_ratios, key=lambda x: x.get('year', ''), reverse=True)
        
        if debt_ratios:
            latest = debt_ratios[0]
            analysis['latest_debt_to_equity'] = latest['debt_to_equity']
            analysis['total_debt'] = latest['total_debt']
            analysis['shareholders_equity'] = latest['shareholders_equity']
            analysis['current_ratio'] = latest['current_ratio']
            
            # Debt trend analysis
            if len(debt_ratios) >= 2:
                recent_de = debt_ratios[0]['debt_to_equity']
                older_de = debt_ratios[-1]['debt_to_equity']
                
                if recent_de > older_de + 0.2:
                    analysis['debt_trend'] = 'Increasing leverage'
                elif recent_de < older_de - 0.2:
                    analysis['debt_trend'] = 'Reducing leverage'
                else:
                    analysis['debt_trend'] = 'Stable leverage'
        
        # Risk assessment
        de_ratio = self._safe_number(analysis['latest_debt_to_equity'])
        current_ratio = self._safe_number(analysis['current_ratio'])
        
        if de_ratio < 0.3:
            risk_level = "Very Low"
        elif de_ratio < 0.6:
            risk_level = "Low"
        elif de_ratio < 1.0:
            risk_level = "Moderate"
        elif de_ratio < 2.0:
            risk_level = "High"
        else:
            risk_level = "Very High"
        
        analysis['debt_risk_assessment'] = risk_level
        
        # Analysis summary
        liquidity_desc = "Strong" if current_ratio > 1.5 else "Adequate" if current_ratio > 1.0 else "Weak"
        
        analysis['analysis_summary'] = (
            f"Debt-to-Equity: {de_ratio:.2f} ({risk_level} risk). "
            f"Current Ratio: {current_ratio:.2f} ({liquidity_desc} liquidity). "
            f"Trend: {analysis['debt_trend']}."
        )
        
        return analysis
    
    def analyze_cash_flow(self, symbol: str) -> Dict[str, Any]:
        """5. Cash Flow Analysis"""
        cash_flow_statements = self.get_cash_flow_statement(symbol, limit=5)
        
        analysis = {
            'cash_flow_trends': [],
            'latest_operating_cash_flow': 0,
            'latest_free_cash_flow': 0,
            'cash_flow_growth': 0,
            'fcf_margin': 0,
            'cash_conversion_quality': '',
            'analysis_summary': ''
        }
        
        if not cash_flow_statements:
            return analysis
        
        # Analyze cash flows for each year
        cf_trends = []
        for statement in cash_flow_statements:
            operating_cf = self._safe_number(statement.get('netCashProvidedByOperatingActivities'))
            capex = abs(self._safe_number(statement.get('capitalExpenditure')))
            free_cash_flow = operating_cf - capex
            
            cf_trends.append({
                'year': statement.get('calendarYear', ''),
                'operating_cash_flow': operating_cf,
                'capital_expenditure': capex,
                'free_cash_flow': free_cash_flow,
                'revenue': self._safe_number(statement.get('revenue'))
            })
        
        # Get revenue data for FCF margin calculation
        income_statements = self.get_income_statement(symbol, limit=5)
        if income_statements:
            revenue_by_year = {stmt.get('calendarYear'): self._safe_number(stmt.get('revenue')) for stmt in income_statements}
            for cf in cf_trends:
                cf['revenue'] = revenue_by_year.get(cf['year'], 0)
                cf['fcf_margin'] = (cf['free_cash_flow'] / cf['revenue'] * 100) if cf['revenue'] > 0 else 0
        
        analysis['cash_flow_trends'] = sorted(cf_trends, key=lambda x: x.get('year', ''), reverse=True)
        
        if cf_trends:
            latest = cf_trends[0]
            analysis['latest_operating_cash_flow'] = latest['operating_cash_flow']
            analysis['latest_free_cash_flow'] = latest['free_cash_flow']
            analysis['fcf_margin'] = round(latest['fcf_margin'], 2)
            
            # Cash flow growth
            if len(cf_trends) >= 2:
                current_fcf = cf_trends[0]['free_cash_flow']
                previous_fcf = cf_trends[1]['free_cash_flow']
                if previous_fcf != 0:
                    analysis['cash_flow_growth'] = round(((current_fcf - previous_fcf) / abs(previous_fcf)) * 100, 2)
        
        # Cash conversion quality assessment
        ocf = self._safe_number(analysis['latest_operating_cash_flow'])
        fcf = self._safe_number(analysis['latest_free_cash_flow'])
        
        if fcf > 0 and ocf > 0:
            conversion_ratio = fcf / ocf
            if conversion_ratio > 0.8:
                analysis['cash_conversion_quality'] = 'Excellent'
            elif conversion_ratio > 0.6:
                analysis['cash_conversion_quality'] = 'Good'
            elif conversion_ratio > 0.3:
                analysis['cash_conversion_quality'] = 'Fair'
            else:
                analysis['cash_conversion_quality'] = 'Poor'
        else:
            analysis['cash_conversion_quality'] = 'Negative' if fcf < 0 else 'Weak'
        
        # Analysis summary with safe formatting
        fcf_desc = "Strong" if fcf > 0 else "Negative"
        growth = self._safe_number(analysis['cash_flow_growth'])
        growth_desc = f"Growth: {growth:+.1f}%" if growth != 0 else ""
        
        analysis['analysis_summary'] = (
            f"{fcf_desc} free cash flow of {self._safe_format_currency(fcf)}. "
            f"FCF Margin: {analysis['fcf_margin']:.1f}%. "
            f"Quality: {analysis['cash_conversion_quality']}. {growth_desc}"
        )
        
        return analysis
    
    def analyze_roe_roce(self, symbol: str) -> Dict[str, Any]:
        """6. ROE / ROCE Analysis"""
        ratios_data = self.get_financial_ratios(symbol, limit=5)
        key_metrics = self.get_key_metrics(symbol, limit=5)
        
        analysis = {
            'roe_trends': [],
            'roce_trends': [],
            'latest_roe': 0,
            'latest_roce': 0,
            'average_roe': 0,
            'roe_stability': 0,
            'profitability_assessment': '',
            'analysis_summary': ''
        }
        
        # Try to get pre-calculated ratios first
        if ratios_data:
            roe_trends = []
            for ratio in ratios_data:
                roe = self._safe_number(ratio.get('returnOnEquity')) * 100
                roce = self._safe_number(ratio.get('returnOnCapitalEmployed')) * 100
                
                roe_trends.append({
                    'year': ratio.get('date', '')[:4],
                    'roe': round(roe, 2),
                    'roce': round(roce, 2)
                })
            
            analysis['roe_trends'] = sorted(roe_trends, key=lambda x: x.get('year', ''), reverse=True)
        
        # Fallback: Calculate manually
        if not analysis['roe_trends']:
            income_statements = self.get_income_statement(symbol, limit=5)
            balance_sheets = self.get_balance_sheet(symbol, limit=5)
            
            if income_statements and balance_sheets:
                income_by_year = {stmt.get('calendarYear'): stmt for stmt in income_statements}
                balance_by_year = {stmt.get('calendarYear'): stmt for stmt in balance_sheets}
                
                roe_trends = []
                for year in income_by_year.keys():
                    if year in balance_by_year:
                        income = income_by_year[year]
                        balance = balance_by_year[year]
                        
                        net_income = self._safe_number(income.get('netIncome'))
                        shareholders_equity = self._safe_number(balance.get('totalEquity') or balance.get('totalStockholdersEquity'), 1)
                        
                        roe = (net_income / shareholders_equity) * 100 if shareholders_equity > 0 else 0
                        
                        total_assets = self._safe_number(balance.get('totalAssets'))
                        current_liabilities = self._safe_number(balance.get('totalCurrentLiabilities'))
                        capital_employed = total_assets - current_liabilities
                        
                        roce = (net_income / capital_employed) * 100 if capital_employed > 0 else 0
                        
                        roe_trends.append({
                            'year': year,
                            'roe': round(roe, 2),
                            'roce': round(roce, 2)
                        })
                
                analysis['roe_trends'] = sorted(roe_trends, key=lambda x: x.get('year', ''), reverse=True)
        
        if analysis['roe_trends']:
            latest = analysis['roe_trends'][0]
            analysis['latest_roe'] = latest['roe']
            analysis['latest_roce'] = latest['roce']
            
            # Calculate average ROE
            roe_values = [trend['roe'] for trend in analysis['roe_trends']]
            analysis['average_roe'] = round(sum(roe_values) / len(roe_values), 2) if roe_values else 0
            
            # ROE stability
            if len(roe_values) > 1:
                roe_std = pd.Series(roe_values).std()
                analysis['roe_stability'] = max(0, 100 - roe_std * 2) if not pd.isna(roe_std) else 0
        
        # Profitability assessment
        roe = self._safe_number(analysis['latest_roe'])
        if roe > 20:
            assessment = "Excellent"
        elif roe > 15:
            assessment = "Good"
        elif roe > 10:
            assessment = "Average"
        elif roe > 5:
            assessment = "Below Average"
        else:
            assessment = "Poor"
        
        analysis['profitability_assessment'] = assessment
        
        # Analysis summary with safe formatting
        roe_value = self._safe_number(analysis['latest_roe'])
        roce_value = self._safe_number(analysis['latest_roce'])
        avg_roe = self._safe_number(analysis['average_roe'])
        
        analysis['analysis_summary'] = (
            f"{assessment} profitability with ROE of {roe_value:.1f}%. "
            f"ROCE: {roce_value:.1f}%. "
            f"5-year average ROE: {avg_roe:.1f}%."
        )
        
        return analysis
    
    def analyze_valuation_ratios(self, symbol: str) -> Dict[str, Any]:
        """7. Valuation Analysis"""
        key_metrics = self.get_key_metrics(symbol, limit=5)
        
        analysis = {
            'current_pe': 0,
            'current_pb': 0,
            'current_ps': 0,
            'current_ev_ebitda': 0,
            'pe_trend': [],
            'pb_trend': [],
            'valuation_summary': '',
            'analysis_summary': ''
        }
        
        # Get current valuation metrics
        if key_metrics:
            latest_metrics = key_metrics[0]
            analysis['current_pe'] = self._safe_number(latest_metrics.get('peRatio'))
            analysis['current_pb'] = self._safe_number(latest_metrics.get('pbRatio'))
            analysis['current_ps'] = self._safe_number(latest_metrics.get('priceToSalesRatio'))
            analysis['current_ev_ebitda'] = self._safe_number(latest_metrics.get('evToEbitda'))
            
            # Historical trends
            pe_trends = []
            pb_trends = []
            
            for metric in key_metrics:
                pe = self._safe_number(metric.get('peRatio'))
                pb = self._safe_number(metric.get('pbRatio'))
                date = metric.get('date', '')
                
                if pe > 0:
                    pe_trends.append({
                        'date': date,
                        'pe_ratio': round(pe, 2)
                    })
                
                if pb > 0:
                    pb_trends.append({
                        'date': date,
                        'pb_ratio': round(pb, 2)
                    })
            
            analysis['pe_trend'] = sorted(pe_trends, key=lambda x: x.get('date', ''), reverse=True)
            analysis['pb_trend'] = sorted(pb_trends, key=lambda x: x.get('date', ''), reverse=True)
        
        # Valuation assessment
        pe = self._safe_number(analysis['current_pe'])
        pb = self._safe_number(analysis['current_pb'])
        
        pe_assessment = "N/A"
        if pe > 0:
            if pe < 10:
                pe_assessment = "Undervalued"
            elif pe < 20:
                pe_assessment = "Fairly valued"
            elif pe < 30:
                pe_assessment = "Expensive"
            else:
                pe_assessment = "Very expensive"
        
        pb_assessment = "N/A"
        if pb > 0:
            if pb < 1.0:
                pb_assessment = "Trading below book value"
            elif pb < 2.0:
                pb_assessment = "Reasonable valuation"
            elif pb < 3.0:
                pb_assessment = "Premium valuation"
            else:
                pb_assessment = "High premium"
        
        analysis['valuation_summary'] = f"PE: {pe_assessment}, PB: {pb_assessment}"
        
        # Generate analysis summary
        pe_str = f"{pe:.1f}" if pe > 0 else "N/A"
        pb_str = f"{pb:.1f}" if pb > 0 else "N/A"
        ps_str = f"{self._safe_number(analysis['current_ps']):.1f}" if analysis['current_ps'] > 0 else "N/A"
        
        analysis['analysis_summary'] = (
            f"Current Valuation - PE: {pe_str}, PB: {pb_str}, P/S: {ps_str}. "
            f"{analysis['valuation_summary']}."
        )
        
        return analysis
    
    def is_indian_stock(self, symbol: str) -> bool:
        """Check if symbol is an Indian stock"""
        return symbol.endswith('.NS') or symbol.endswith('.BO')
    
    def get_basic_stock_info(self, symbol: str) -> Dict[str, Any]:
        """Get basic stock info using yfinance (works for all stocks)"""
        try:
            import yfinance as yf
            stock = yf.Ticker(symbol)
            
            # Get current price
            hist = stock.history(period="2d")
            if hist.empty:
                return {}
            
            current_price = self._safe_number(hist['Close'].iloc[-1])
            prev_close = self._safe_number(hist['Close'].iloc[0]) 
            change = current_price - prev_close
            change_percent = (change / prev_close) * 100 if prev_close > 0 else 0
            
            # Get company info
            info = stock.info
            
            return {
                'symbol': symbol,
                'company_name': info.get('longName', info.get('shortName', symbol)),
                'current_price': current_price,
                'previous_close': prev_close,
                'change': change,
                'change_percent': change_percent,
                'currency': info.get('currency', 'INR' if self.is_indian_stock(symbol) else 'USD'),
                'market_cap': self._safe_number(info.get('marketCap', 0)),
                'sector': info.get('sector', ''),
                'industry': info.get('industry', ''),
                'description': info.get('longBusinessSummary', ''),
                'employee_count': self._safe_number(info.get('fullTimeEmployees', 0)),
                'pe_ratio': self._safe_number(info.get('forwardPE', 0)),
                'pb_ratio': self._safe_number(info.get('priceToBook', 0)),
                'dividend_yield': self._safe_number(info.get('dividendYield', 0)) * 100,
                'volume': self._safe_number(hist['Volume'].iloc[-1] if len(hist) > 0 else 0)
            }
            
        except Exception as e:
            st.warning(f"Error getting basic info for {symbol}: {e}")
            return {}
    
    def analyze_indian_stock(self, symbol: str) -> Dict[str, Any]:
        """Analyze Indian stock using yfinance and Alpha Vantage data"""
        
        st.info(f"Analyzing Indian stock {symbol} using yfinance + Alpha Vantage...")
        
        # Get basic info from yfinance
        basic_info = self.get_basic_stock_info(symbol)
        
        if not basic_info:
            return {}
        
        # Create analysis structure with available data
        analyses = {
            'basic_info': basic_info,
            'business_model': {
                'company_name': basic_info.get('company_name', ''),
                'sector': basic_info.get('sector', ''),
                'industry': basic_info.get('industry', ''),
                'business_description': basic_info.get('description', '')[:500] + '...' if basic_info.get('description') else '',
                'market_cap': basic_info.get('market_cap', 0),
                'employee_count': basic_info.get('employee_count', 0),
                'analysis_summary': f"Indian stock in {basic_info.get('sector', 'Unknown')} sector. Market cap: {self._safe_format_currency(basic_info.get('market_cap', 0), '₹')}. Limited fundamental data available for Indian stocks via free APIs."
            },
            'current_valuation': {
                'current_price': basic_info.get('current_price', 0),
                'change': basic_info.get('change', 0),
                'change_percent': basic_info.get('change_percent', 0),
                'current_pe': basic_info.get('pe_ratio', 0),
                'current_pb': basic_info.get('pb_ratio', 0),
                'dividend_yield': basic_info.get('dividend_yield', 0),
                'volume': basic_info.get('volume', 0),
                'currency': basic_info.get('currency', 'INR'),
                'analysis_summary': f"Current Price: {basic_info.get('currency', 'INR')} {basic_info.get('current_price', 0):.2f} ({basic_info.get('change_percent', 0):+.2f}%). P/E: {basic_info.get('pe_ratio', 0):.1f}, P/B: {basic_info.get('pb_ratio', 0):.1f}"
            },
            'data_limitations': {
                'message': "Indian Stock Analysis Limitations",
                'details': [
                    "FMP API does not support Indian stocks",
                    "Financial statements data limited via free APIs", 
                    "Using yfinance for basic metrics and price data",
                    "For comprehensive analysis, consider paid Indian stock APIs like BSE/NSE official APIs"
                ],
                'available_data': [
                    "Current stock price and basic metrics",
                    "Company sector and industry classification", 
                    "Market capitalization",
                    "Basic valuation ratios (P/E, P/B)",
                    "Historical price charts and technical analysis"
                ]
            }
        }
        
        return analyses
    
    def get_comprehensive_analysis(self, symbol: str) -> Dict[str, Any]:
        """Perform comprehensive analysis - use different approach for Indian stocks"""
        
        # Check if it's an Indian stock
        if self.is_indian_stock(symbol):
            return self.analyze_indian_stock(symbol)
        
        # Use FMP API for US and other supported stocks
        st.info(f"Analyzing {symbol} using FMP API... ({self.request_count}/{self.daily_limit} API calls used today)")
        
        progress_bar = st.progress(0)
        
        analyses = {}
        
        try:
            progress_bar.progress(1/7)
            analyses['business_model'] = self.analyze_company_business_model(symbol)
            
            progress_bar.progress(2/7)
            analyses['revenue_trends'] = self.analyze_revenue_and_profit_trends(symbol)
            
            progress_bar.progress(3/7)
            analyses['operating_margins'] = self.analyze_operating_margins(symbol)
            
            progress_bar.progress(4/7)
            analyses['debt_levels'] = self.analyze_debt_levels(symbol)
            
            progress_bar.progress(5/7)
            analyses['cash_flow'] = self.analyze_cash_flow(symbol)
            
            progress_bar.progress(6/7)
            analyses['roe_roce'] = self.analyze_roe_roce(symbol)
            
            progress_bar.progress(7/7)
            analyses['valuation'] = self.analyze_valuation_ratios(symbol)
            
        except Exception as e:
            st.error(f"Error during analysis: {str(e)[:100]}")
            
        progress_bar.empty()
        
        st.success(f"Analysis complete! Used {self.request_count}/{self.daily_limit} FMP API calls today.")
        
        return analyses