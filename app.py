from typing import Dict
import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import numpy as np
from datetime import datetime, timedelta
import time

# Import our modular components
from config import Config
from fmp_analyzer import FMPAnalyzer
from financial_calculator import FinancialCalculator
from data_fetcher import DataFetcher
from technical_analyzer import TechnicalAnalyzer

# Custom CSS for professional styling
def load_css():
    st.markdown("""
    <style>
    .main-header {
        background: linear-gradient(90deg, #1e3a8a 0%, #3b82f6 100%);
        padding: 2rem;
        border-radius: 10px;
        color: white;
        text-align: center;
        margin-bottom: 2rem;
    }
    
    .analysis-section {
        background: #ffffff;
        padding: 1.5rem;
        border-radius: 10px;
        border: 1px solid #e5e7eb;
        margin: 1rem 0;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        color: #1f2937;
    }
    
    .analysis-section h1, .analysis-section h2, .analysis-section h3, .analysis-section h4, .analysis-section h5, .analysis-section h6 {
        color: #1f2937;
    }
    
    .analysis-section p, .analysis-section li, .analysis-section div {
        color: #374151;
    }
    
    .metric-card {
        background: #f8fafc;
        padding: 1rem;
        border-radius: 8px;
        border-left: 4px solid #3b82f6;
        margin: 0.5rem 0;
        color: #1f2937;
    }
    
    .financial-score {
        background: linear-gradient(45deg, #10b981, #059669);
        color: white;
        padding: 1rem;
        border-radius: 10px;
        text-align: center;
        margin: 1rem 0;
    }
    
    .warning-card {
        background: #fef7cd;
        border-left: 4px solid #f59e0b;
        padding: 1rem;
        border-radius: 8px;
        margin: 1rem 0;
        color: #1f2937;
    }
    
    .success-card {
        background: #d1fae5;
        border-left: 4px solid #10b981;
        padding: 1rem;
        border-radius: 8px;
        margin: 1rem 0;
        color: #1f2937;
    }
    
    .stButton > button {
        background: linear-gradient(90deg, #3b82f6 0%, #6366f1 100%);
        color: white;
        border: none;
        border-radius: 8px;
        padding: 0.75rem 2rem;
        font-weight: 600;
        transition: all 0.3s ease;
    }
    
    .stButton > button:hover {
        transform: translateY(-2px);
        box-shadow: 0 4px 12px rgba(59, 130, 246, 0.4);
    }
    
    .input-section {
        background: #f8fafc;
        padding: 1.5rem;
        border-radius: 10px;
        border: 1px solid #e5e7eb;
        margin: 1rem 0;
        color: #1f2937;
    }
    
    .input-section h1, .input-section h2, .input-section h3, .input-section h4, .input-section h5, .input-section h6 {
        color: #1f2937;
    }
    
    .input-section p {
        color: #374151;
    }
    </style>
    """, unsafe_allow_html=True)

class ModularEquityAnalyzer:
    """Main application class that coordinates all modules"""
    
    def __init__(self):
        self.config = Config()
        self.fmp_analyzer = FMPAnalyzer()
        self.financial_calculator = FinancialCalculator()
        self.data_fetcher = DataFetcher()
        self.technical_analyzer = TechnicalAnalyzer()
    
    def safe_number(self, value, default=0):
        """Safely convert value to number"""
        try:
            if value is None:
                return default
            return float(value)
        except (ValueError, TypeError):
            return default
    
    def create_financial_overview_chart(self, analyses: Dict):
        """Create visual overview of financial metrics"""
        metrics = []
        values = []
        
        # Extract key metrics with safe handling
        if 'roe_roce' in analyses and analyses['roe_roce'].get('latest_roe'):
            roe = self.safe_number(analyses['roe_roce']['latest_roe'])
            if roe > 0:
                metrics.append('ROE (%)')
                values.append(roe)
        
        if 'operating_margins' in analyses and analyses['operating_margins'].get('latest_operating_margin'):
            margin = self.safe_number(analyses['operating_margins']['latest_operating_margin'])
            if margin != 0:
                metrics.append('Operating Margin (%)')
                values.append(margin)
        
        if 'debt_levels' in analyses and analyses['debt_levels'].get('latest_debt_to_equity'):
            de_ratio = self.safe_number(analyses['debt_levels']['latest_debt_to_equity'])
            if de_ratio >= 0:
                metrics.append('Debt/Equity Ratio')
                values.append(de_ratio)
        
        if 'valuation' in analyses and analyses['valuation'].get('current_pe'):
            pe = self.safe_number(analyses['valuation']['current_pe'])
            if pe > 0:
                metrics.append('P/E Ratio')
                values.append(min(pe, 50))  # Cap for visualization
        
        if len(metrics) >= 3:
            fig = go.Figure(data=go.Bar(
                x=metrics,
                y=values,
                marker_color=['#10b981', '#3b82f6', '#f59e0b', '#ef4444'][:len(metrics)]
            ))
            
            fig.update_layout(
                title="Key Financial Metrics Overview",
                xaxis_title="Metrics",
                yaxis_title="Values",
                height=400,
                showlegend=False
            )
            
            return fig
        
        return None
    
    def create_trend_analysis_chart(self, analyses: Dict):
        """Create trend analysis chart for revenue and profits"""
        if 'revenue_trends' not in analyses:
            return None
        
        revenue_trends = analyses['revenue_trends'].get('revenue_trend', [])
        profit_trends = analyses['revenue_trends'].get('profit_trend', [])
        
        if not revenue_trends or not profit_trends:
            return None
        
        fig = make_subplots(
            rows=2, cols=1,
            subplot_titles=('Revenue Trend', 'Profit Trend'),
            vertical_spacing=0.1
        )
        
        # Revenue trend
        years = [str(item.get('year', '')) for item in revenue_trends]
        revenues = [self.safe_number(item.get('revenue', 0)) for item in revenue_trends]
        
        fig.add_trace(
            go.Scatter(x=years, y=revenues, mode='lines+markers', name='Revenue', line=dict(color='#3b82f6')),
            row=1, col=1
        )
        
        # Profit trend
        profits = [self.safe_number(item.get('profit', 0)) for item in profit_trends]
        
        fig.add_trace(
            go.Scatter(x=years, y=profits, mode='lines+markers', name='Profit', line=dict(color='#10b981')),
            row=2, col=1
        )
        
        fig.update_layout(height=500, showlegend=False, title="Financial Trends Analysis")
        
        return fig
    
    def display_financial_health_score(self, analyses: Dict):
        """Calculate and display overall financial health score"""
        ratios = {}
        
        # Extract ratios safely
        if 'roe_roce' in analyses:
            ratios['roe'] = self.safe_number(analyses['roe_roce'].get('latest_roe', 0))
        
        if 'debt_levels' in analyses:
            ratios['debt_to_equity'] = self.safe_number(analyses['debt_levels'].get('latest_debt_to_equity', 0))
            ratios['current_ratio'] = self.safe_number(analyses['debt_levels'].get('current_ratio', 0))
        
        if 'operating_margins' in analyses:
            ratios['operating_margin'] = self.safe_number(analyses['operating_margins'].get('latest_operating_margin', 0))
        
        if 'valuation' in analyses:
            ratios['pe_ratio'] = self.safe_number(analyses['valuation'].get('current_pe', 0))
        
        if ratios:
            health_assessment = self.financial_calculator.assess_financial_health(ratios)
            
            # Display health score
            score = health_assessment['health_score']
            assessment = health_assessment['overall_health']
            
            score_color = "#10b981" if score >= 70 else "#f59e0b" if score >= 50 else "#ef4444"
            
            st.markdown(f"""
            <div class="financial-score" style="background: {score_color};">
                <h3>Financial Health Score</h3>
                <h1>{score}/100</h1>
                <h4>{assessment}</h4>
            </div>
            """, unsafe_allow_html=True)
            
            # Display individual assessments
            st.markdown("### Key Metric Reviews")
            for assessment_text in health_assessment['individual_assessments']:
                st.markdown(f"• {assessment_text}")
            
            # Display recommendation
            st.markdown("### Investment Suggestion")
            st.markdown(f'<div class="analysis-section">{health_assessment["recommendation"]}</div>', 
                       unsafe_allow_html=True)
    
    def display_comprehensive_analysis(self, symbol: str, analyses: Dict):
        """Display financial analysis results"""
        
        st.markdown(f"## Analysis Results: {symbol}")
        
        # Create tabs for different analysis sections
        tab1, tab2, tab3, tab4 = st.tabs([
            "Business Overview", 
            "Financial Performance", 
            "Valuation & Health", 
            "Charts & Trends"
        ])
        
        with tab1:
            # Current Stock Price Section
            current_price_data = None
            if 'current_valuation' in analyses:
                current_price_data = analyses['current_valuation']
            elif 'basic_info' in analyses:
                current_price_data = analyses['basic_info']
            
            if current_price_data:
                st.markdown("### Current Stock Price")
                
                current_price = self.safe_number(current_price_data.get('current_price', 0))
                change = self.safe_number(current_price_data.get('change', 0))
                change_percent = self.safe_number(current_price_data.get('change_percent', 0))
                currency = current_price_data.get('currency', 'USD')
                
                # Determine color based on change
                if change >= 0:
                    color = "#10b981"  # Green
                    change_indicator = "+"
                else:
                    color = "#ef4444"  # Red
                    change_indicator = ""
                
                # Display price with color coding
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.markdown(f"""
                    <div style="background: {color}; color: white; padding: 1rem; border-radius: 8px; text-align: center;">
                        <h2>{currency} {current_price:.2f}</h2>
                        <p>{change_indicator}{change:.2f} ({change_indicator}{change_percent:.2f}%)</p>
                    </div>
                    """, unsafe_allow_html=True)
                
                with col2:
                    if current_price_data.get('volume'):
                        volume = self.safe_number(current_price_data.get('volume', 0))
                        st.metric("Volume", f"{volume:,.0f}")
                
                with col3:
                    if current_price_data.get('dividend_yield'):
                        div_yield = self.safe_number(current_price_data.get('dividend_yield', 0))
                        st.metric("Dividend Yield", f"{div_yield:.2f}%")
            
            # Business Model Analysis
            if 'business_model' in analyses:
                bm = analyses['business_model']
                st.markdown("### Company Profile")
                
                col1, col2 = st.columns(2)
                with col1:
                    st.metric("Company", bm.get('company_name', 'N/A'))
                    st.metric("Sector", bm.get('sector', 'N/A'))
                    st.metric("Industry", bm.get('industry', 'N/A'))
                
                with col2:
                    market_cap = self.safe_number(bm.get('market_cap'))
                    if market_cap > 0:
                        currency_symbol = "₹" if symbol.endswith('.NS') or symbol.endswith('.BO') else "$"
                        st.metric("Market Cap", f"{currency_symbol}{market_cap:,.0f}")
                    
                    employee_count = int(self.safe_number(bm.get('employee_count')))
                    if employee_count > 0:
                        st.metric("Employees", f"{employee_count:,}")
                
                if bm.get('business_description'):
                    st.markdown("### Business Description")
                    st.markdown(f'<div class="analysis-section">{bm["business_description"][:500]}...</div>', 
                               unsafe_allow_html=True)
                
                if bm.get('analysis_summary'):
                    st.markdown("### Business Summary")
                    st.markdown(f'<div class="success-card">{bm["analysis_summary"]}</div>', 
                               unsafe_allow_html=True)
        
        with tab2:
            # Revenue and Profit Trends
            if 'revenue_trends' in analyses:
                rt = analyses['revenue_trends']
                st.markdown("### Revenue & Profit Analysis")
                
                col1, col2, col3 = st.columns(3)
                with col1:
                    revenue_growth = self.safe_number(rt.get('revenue_growth_latest', 0))
                    revenue_cagr = self.safe_number(rt.get('revenue_cagr', 0))
                    st.metric("Revenue Growth (Latest)", f"{revenue_growth:+.1f}%")
                    st.metric("Revenue CAGR", f"{revenue_cagr:+.1f}%")
                
                with col2:
                    profit_growth = self.safe_number(rt.get('profit_growth_latest', 0))
                    profit_cagr = self.safe_number(rt.get('profit_cagr', 0))
                    st.metric("Profit Growth (Latest)", f"{profit_growth:+.1f}%")
                    st.metric("Profit CAGR", f"{profit_cagr:+.1f}%")
                
                with col3:
                    consistency_score = self.safe_number(rt.get('consistency_score', 0))
                    st.metric("Growth Stability", f"{consistency_score:.0f}/100")
                
                if rt.get('trend_analysis'):
                    st.markdown(f'<div class="metric-card">{rt["trend_analysis"]}</div>', 
                               unsafe_allow_html=True)
            
            # Operating Margins
            if 'operating_margins' in analyses:
                om = analyses['operating_margins']
                st.markdown("### Operating Performance")
                
                col1, col2 = st.columns(2)
                with col1:
                    latest_margin = self.safe_number(om.get('latest_operating_margin', 0))
                    avg_margin = self.safe_number(om.get('average_margin', 0))
                    st.metric("Current Operating Margin", f"{latest_margin:.1f}%")
                    st.metric("Average Margin (5Y)", f"{avg_margin:.1f}%")
                
                with col2:
                    st.metric("Margin Trend", om.get('margin_trend', 'N/A'))
                    margin_stability = self.safe_number(om.get('margin_stability', 0))
                    st.metric("Margin Stability", f"{margin_stability:.0f}/100")
                
                if om.get('analysis_summary'):
                    st.markdown(f'<div class="metric-card">{om["analysis_summary"]}</div>', 
                               unsafe_allow_html=True)
            
            # Cash Flow Analysis
            if 'cash_flow' in analyses:
                cf = analyses['cash_flow']
                st.markdown("### Cash Flow Performance")
                
                col1, col2 = st.columns(2)
                with col1:
                    operating_cf = self.safe_number(cf.get('latest_operating_cash_flow', 0))
                    free_cf = self.safe_number(cf.get('latest_free_cash_flow', 0))
                    st.metric("Operating Cash Flow", f"${operating_cf:,.0f}")
                    st.metric("Free Cash Flow", f"${free_cf:,.0f}")
                
                with col2:
                    fcf_margin = self.safe_number(cf.get('fcf_margin', 0))
                    st.metric("FCF Margin", f"{fcf_margin:.1f}%")
                    st.metric("Cash Quality", cf.get('cash_conversion_quality', 'N/A'))
                
                if cf.get('analysis_summary'):
                    st.markdown(f'<div class="metric-card">{cf["analysis_summary"]}</div>', 
                               unsafe_allow_html=True)
        
        with tab3:
            # Display Financial Health Score
            self.display_financial_health_score(analyses)
            
            # Debt Analysis
            if 'debt_levels' in analyses:
                dl = analyses['debt_levels']
                st.markdown("### Debt & Liquidity Analysis")
                
                col1, col2 = st.columns(2)
                with col1:
                    de_ratio = self.safe_number(dl.get('latest_debt_to_equity', 0))
                    current_ratio = self.safe_number(dl.get('current_ratio', 0))
                    st.metric("Debt-to-Equity", f"{de_ratio:.2f}")
                    st.metric("Current Ratio", f"{current_ratio:.2f}")
                
                with col2:
                    st.metric("Debt Trend", dl.get('debt_trend', 'N/A'))
                    st.metric("Risk Level", dl.get('debt_risk_assessment', 'N/A'))
                
                if dl.get('analysis_summary'):
                    st.markdown(f'<div class="metric-card">{dl["analysis_summary"]}</div>', 
                               unsafe_allow_html=True)
            
            # ROE/ROCE Analysis
            if 'roe_roce' in analyses:
                roe = analyses['roe_roce']
                st.markdown("### Profitability Analysis")
                
                col1, col2 = st.columns(2)
                with col1:
                    latest_roe = self.safe_number(roe.get('latest_roe', 0))
                    latest_roce = self.safe_number(roe.get('latest_roce', 0))
                    st.metric("Return on Equity", f"{latest_roe:.1f}%")
                    st.metric("Return on Capital", f"{latest_roce:.1f}%")
                
                with col2:
                    avg_roe = self.safe_number(roe.get('average_roe', 0))
                    st.metric("5-Year Avg ROE", f"{avg_roe:.1f}%")
                    st.metric("Performance Rating", roe.get('profitability_assessment', 'N/A'))
                
                if roe.get('analysis_summary'):
                    st.markdown(f'<div class="metric-card">{roe["analysis_summary"]}</div>', 
                               unsafe_allow_html=True)
            
            # Valuation Analysis
            if 'valuation' in analyses:
                val = analyses['valuation']
                st.markdown("### Valuation Metrics")
                
                col1, col2 = st.columns(2)
                with col1:
                    current_pe = self.safe_number(val.get('current_pe', 0))
                    current_pb = self.safe_number(val.get('current_pb', 0))
                    if current_pe > 0:
                        st.metric("P/E Ratio", f"{current_pe:.1f}")
                    if current_pb > 0:
                        st.metric("P/B Ratio", f"{current_pb:.1f}")
                
                with col2:
                    current_ps = self.safe_number(val.get('current_ps', 0))
                    current_ev_ebitda = self.safe_number(val.get('current_ev_ebitda', 0))
                    if current_ps > 0:
                        st.metric("P/S Ratio", f"{current_ps:.1f}")
                    if current_ev_ebitda > 0:
                        st.metric("EV/EBITDA", f"{current_ev_ebitda:.1f}")
                
                if val.get('analysis_summary'):
                    st.markdown(f'<div class="metric-card">{val["analysis_summary"]}</div>', 
                               unsafe_allow_html=True)
        
        with tab4:
            # Display charts
            overview_chart = self.create_financial_overview_chart(analyses)
            if overview_chart:
                st.plotly_chart(overview_chart, use_container_width=True)
            
            trend_chart = self.create_trend_analysis_chart(analyses)
            if trend_chart:
                st.plotly_chart(trend_chart, use_container_width=True)
            
            # Ratio comparison table
            st.markdown("### Financial Ratios Summary")
            
            ratios = {}
            if 'roe_roce' in analyses:
                ratios['roe'] = self.safe_number(analyses['roe_roce'].get('latest_roe', 0))
                ratios['roce'] = self.safe_number(analyses['roe_roce'].get('latest_roce', 0))
            
            if 'debt_levels' in analyses:
                ratios['debt_to_equity'] = self.safe_number(analyses['debt_levels'].get('latest_debt_to_equity', 0))
                ratios['current_ratio'] = self.safe_number(analyses['debt_levels'].get('current_ratio', 0))
            
            if 'operating_margins' in analyses:
                ratios['operating_margin'] = self.safe_number(analyses['operating_margins'].get('latest_operating_margin', 0))
            
            if 'valuation' in analyses:
                pe = self.safe_number(analyses['valuation'].get('current_pe', 0))
                pb = self.safe_number(analyses['valuation'].get('current_pb', 0))
                if pe > 0:
                    ratios['pe_ratio'] = pe
                if pb > 0:
                    ratios['pb_ratio'] = pb
            
            if ratios:
                ratio_table = self.financial_calculator.create_ratio_summary_table(ratios)
                st.dataframe(ratio_table, use_container_width=True)

def main():
    st.set_page_config(
        page_title="Professional Financial Analyzer", 
        layout="wide"
    )
    
    load_css()
    
    # Initialize the app
    analyzer = ModularEquityAnalyzer()
    
    # Header
    st.markdown("""
    <div class="main-header">
        <h1>Professional Financial Analyzer</h1>
        <p>Complete financial analysis with key business metrics</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Main interface
    st.markdown("""
    <div class="input-section">
        <h3>Stock Analysis</h3>
        <p>Enter a stock symbol to get complete financial analysis including business review, profit metrics, debt analysis, and valuation.</p>
    </div>
    """, unsafe_allow_html=True)
    
    col1, col2 = st.columns([3, 1])
    
    with col1:
        symbol = st.text_input(
            "Stock Symbol",
            placeholder="Enter ticker symbol (e.g., AAPL, MSFT, RELIANCE.NS)",
            help="US stocks: AAPL, MSFT, GOOGL | Indian stocks: Add .NS suffix (RELIANCE.NS)"
        )
    
    with col2:
        st.markdown("<br>", unsafe_allow_html=True)
        analyze_button = st.button("Analyze", type="primary")
    
    # Perform analysis
    if analyze_button and symbol:
        # Clean up symbol
        symbol = symbol.strip().upper()
        
        st.markdown(f"## Analysis Results for {symbol}")
        
        # Create progress container
        with st.spinner("Performing complete financial analysis..."):
            
            # Get analysis
            try:
                analyses = analyzer.fmp_analyzer.get_comprehensive_analysis(symbol)
                
                if analyses and any(analyses.values()):
                    # Display the analysis
                    analyzer.display_comprehensive_analysis(symbol, analyses)
                    
                    # Show completion message
                    st.success(f"Analysis complete for {symbol}")
                    
                else:
                    st.error(f"Unable to fetch data for {symbol}. Please verify the symbol and try again.")
                    
                    # Suggest alternatives
                    st.markdown("### Help")
                    if symbol.endswith('.NS') or symbol.endswith('.BO'):
                        st.markdown("""
                        **For Indian Stocks:**
                        - Use .NS for NSE listed stocks (e.g., RELIANCE.NS, TCS.NS)
                        - Use .BO for BSE listed stocks
                        - Make sure the company is actively traded
                        """)
                    else:
                        st.markdown("""
                        **For US Stocks:**
                        - Check the correct ticker symbol
                        - Make sure the company is publicly traded
                        - Try popular symbols like AAPL, MSFT, GOOGL
                        """)
            
            except Exception as e:
                st.error(f"Analysis error occurred. Please try again with a different symbol.")
    
    elif analyze_button:
        st.warning("Please enter a stock symbol to analyze.")
    
    # Footer
    st.markdown("---")
    st.markdown("""
    <div style="text-align: center; color: #666; margin-top: 2rem;">
        <p>Professional Financial Analyzer | For Educational Purposes Only</p>
        <p>This analysis is not financial advice. Please consult with a qualified financial advisor.</p>
    </div>
    """, unsafe_allow_html=True)

if __name__ == "__main__":
    main()