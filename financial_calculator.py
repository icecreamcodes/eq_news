import pandas as pd
import numpy as np
from typing import Dict, List, Optional, Any
from config import Config

class FinancialCalculator:
    """Financial calculator for manual ratio calculations when API data is unavailable"""
    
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
    
    def calculate_pe_ratio(self, market_price: float, earnings_per_share: float) -> float:
        """Calculate Price-to-Earnings ratio"""
        market_price = self.safe_number(market_price)
        earnings_per_share = self.safe_number(earnings_per_share)
        if earnings_per_share > 0:
            return round(market_price / earnings_per_share, 2)
        return 0
    
    def calculate_pb_ratio(self, market_price: float, book_value_per_share: float) -> float:
        """Calculate Price-to-Book ratio"""
        market_price = self.safe_number(market_price)
        book_value_per_share = self.safe_number(book_value_per_share)
        if book_value_per_share > 0:
            return round(market_price / book_value_per_share, 2)
        return 0
    
    def calculate_debt_to_equity(self, total_debt: float, shareholders_equity: float) -> float:
        """Calculate Debt-to-Equity ratio"""
        total_debt = self.safe_number(total_debt)
        shareholders_equity = self.safe_number(shareholders_equity)
        if shareholders_equity > 0:
            return round(total_debt / shareholders_equity, 2)
        return 0
    
    def calculate_current_ratio(self, current_assets: float, current_liabilities: float) -> float:
        """Calculate Current ratio"""
        current_assets = self.safe_number(current_assets)
        current_liabilities = self.safe_number(current_liabilities)
        if current_liabilities > 0:
            return round(current_assets / current_liabilities, 2)
        return 0
    
    def calculate_roe(self, net_income: float, shareholders_equity: float) -> float:
        """Calculate Return on Equity"""
        net_income = self.safe_number(net_income)
        shareholders_equity = self.safe_number(shareholders_equity)
        if shareholders_equity > 0:
            return round((net_income / shareholders_equity) * 100, 2)
        return 0
    
    def calculate_roce(self, net_income: float, total_assets: float, current_liabilities: float) -> float:
        """Calculate Return on Capital Employed"""
        net_income = self.safe_number(net_income)
        total_assets = self.safe_number(total_assets)
        current_liabilities = self.safe_number(current_liabilities)
        capital_employed = total_assets - current_liabilities
        if capital_employed > 0:
            return round((net_income / capital_employed) * 100, 2)
        return 0
    
    def calculate_operating_margin(self, operating_income: float, revenue: float) -> float:
        """Calculate Operating margin"""
        operating_income = self.safe_number(operating_income)
        revenue = self.safe_number(revenue)
        if revenue > 0:
            return round((operating_income / revenue) * 100, 2)
        return 0
    
    def calculate_net_margin(self, net_income: float, revenue: float) -> float:
        """Calculate Net profit margin"""
        net_income = self.safe_number(net_income)
        revenue = self.safe_number(revenue)
        if revenue > 0:
            return round((net_income / revenue) * 100, 2)
        return 0
    
    def calculate_free_cash_flow(self, operating_cash_flow: float, capital_expenditure: float) -> float:
        """Calculate Free Cash Flow"""
        operating_cash_flow = self.safe_number(operating_cash_flow)
        capital_expenditure = self.safe_number(capital_expenditure)
        return operating_cash_flow - abs(capital_expenditure)
    
    def calculate_eps(self, net_income: float, shares_outstanding: float) -> float:
        """Calculate Earnings Per Share"""
        net_income = self.safe_number(net_income)
        shares_outstanding = self.safe_number(shares_outstanding)
        if shares_outstanding > 0:
            return round(net_income / shares_outstanding, 2)
        return 0
    
    def calculate_revenue_growth(self, current_revenue: float, previous_revenue: float) -> float:
        """Calculate revenue growth rate"""
        current_revenue = self.safe_number(current_revenue)
        previous_revenue = self.safe_number(previous_revenue)
        if previous_revenue > 0:
            return round(((current_revenue - previous_revenue) / previous_revenue) * 100, 2)
        return 0
    
    def assess_financial_health(self, ratios: Dict[str, float]) -> Dict[str, Any]:
        """Assess overall financial health based on calculated ratios"""
        
        health_score = 0
        max_score = 0
        assessments = []
        
        # ROE Assessment
        if 'roe' in ratios:
            roe = self.safe_number(ratios['roe'])
            max_score += 20
            if roe >= self.thresholds['good_roe']:
                health_score += 20
                assessments.append(f"Excellent ROE ({roe:.1f}%)")
            elif roe >= 10:
                health_score += 15
                assessments.append(f"Good ROE ({roe:.1f}%)")
            elif roe >= 5:
                health_score += 10
                assessments.append(f"Fair ROE ({roe:.1f}%)")
            else:
                health_score += 0
                assessments.append(f"Poor ROE ({roe:.1f}%)")
        
        # Debt-to-Equity Assessment
        if 'debt_to_equity' in ratios:
            de_ratio = self.safe_number(ratios['debt_to_equity'])
            max_score += 20
            if de_ratio <= 0.3:
                health_score += 20
                assessments.append(f"Very low debt ({de_ratio:.2f})")
            elif de_ratio <= 0.6:
                health_score += 15
                assessments.append(f"Low debt ({de_ratio:.2f})")
            elif de_ratio <= 1.0:
                health_score += 10
                assessments.append(f"Moderate debt ({de_ratio:.2f})")
            elif de_ratio <= 2.0:
                health_score += 5
                assessments.append(f"High debt ({de_ratio:.2f})")
            else:
                health_score += 0
                assessments.append(f"Very high debt ({de_ratio:.2f})")
        
        # Current Ratio Assessment
        if 'current_ratio' in ratios:
            cr = self.safe_number(ratios['current_ratio'])
            max_score += 15
            if cr >= 2.0:
                health_score += 15
                assessments.append(f"Excellent liquidity ({cr:.2f})")
            elif cr >= 1.5:
                health_score += 12
                assessments.append(f"Good liquidity ({cr:.2f})")
            elif cr >= 1.0:
                health_score += 8
                assessments.append(f"Adequate liquidity ({cr:.2f})")
            else:
                health_score += 0
                assessments.append(f"Poor liquidity ({cr:.2f})")
        
        # Operating Margin Assessment
        if 'operating_margin' in ratios:
            om = self.safe_number(ratios['operating_margin'])
            max_score += 15
            if om >= 20:
                health_score += 15
                assessments.append(f"Excellent margins ({om:.1f}%)")
            elif om >= 15:
                health_score += 12
                assessments.append(f"Good margins ({om:.1f}%)")
            elif om >= 10:
                health_score += 8
                assessments.append(f"Fair margins ({om:.1f}%)")
            else:
                health_score += 0
                assessments.append(f"Poor margins ({om:.1f}%)")
        
        # PE Ratio Assessment
        if 'pe_ratio' in ratios:
            pe = self.safe_number(ratios['pe_ratio'])
            max_score += 10
            if 10 <= pe <= 20:
                health_score += 10
                assessments.append(f"Fair valuation (PE: {pe:.1f})")
            elif 5 <= pe < 10:
                health_score += 8
                assessments.append(f"Potentially undervalued (PE: {pe:.1f})")
            elif 20 < pe <= 30:
                health_score += 6
                assessments.append(f"Expensive (PE: {pe:.1f})")
            elif pe > 30:
                health_score += 2
                assessments.append(f"Very expensive (PE: {pe:.1f})")
            else:
                health_score += 0
                assessments.append(f"Unusual valuation (PE: {pe:.1f})")
        
        # Calculate final score
        final_score = (health_score / max_score * 100) if max_score > 0 else 0
        
        # Overall assessment
        if final_score >= 80:
            overall_health = "Excellent"
        elif final_score >= 65:
            overall_health = "Good"
        elif final_score >= 50:
            overall_health = "Fair"
        elif final_score >= 35:
            overall_health = "Poor"
        else:
            overall_health = "Very Poor"
        
        return {
            'health_score': round(final_score, 1),
            'overall_health': overall_health,
            'individual_assessments': assessments,
            'recommendation': self._get_health_recommendation(final_score, assessments)
        }
    
    def _get_health_recommendation(self, score: float, assessments: List[str]) -> str:
        """Generate recommendation based on financial health score"""
        
        if score >= 80:
            return ("Strong financial position. Company shows excellent fundamentals across key metrics. "
                   "Consider for long-term investment with regular monitoring.")
        
        elif score >= 65:
            return ("Solid financial foundation with good performance in most areas. "
                   "Minor weaknesses present but overall investment-worthy with proper due diligence.")
        
        elif score >= 50:
            return ("Mixed financial signals. Some strengths balanced by notable weaknesses. "
                   "Requires careful analysis of specific business context and industry comparison.")
        
        elif score >= 35:
            return ("Below-average financial health with multiple concerns. "
                   "High-risk investment requiring thorough analysis of turnaround potential.")
        
        else:
            return ("Significant financial challenges across multiple metrics. "
                   "Very high-risk investment suitable only for speculative strategies.")
    
    def create_ratio_summary_table(self, ratios: Dict[str, float]) -> pd.DataFrame:
        """Create a formatted summary table of financial ratios"""
        
        ratio_definitions = {
            'pe_ratio': {'name': 'P/E Ratio', 'description': 'Price-to-Earnings', 'good_range': '10-20'},
            'pb_ratio': {'name': 'P/B Ratio', 'description': 'Price-to-Book', 'good_range': '1-3'},
            'debt_to_equity': {'name': 'D/E Ratio', 'description': 'Debt-to-Equity', 'good_range': '<1.0'},
            'current_ratio': {'name': 'Current Ratio', 'description': 'Current Assets/Liabilities', 'good_range': '>1.5'},
            'roe': {'name': 'ROE (%)', 'description': 'Return on Equity', 'good_range': '>15%'},
            'roce': {'name': 'ROCE (%)', 'description': 'Return on Capital Employed', 'good_range': '>15%'},
            'operating_margin': {'name': 'Op. Margin (%)', 'description': 'Operating Margin', 'good_range': '>15%'},
            'net_margin': {'name': 'Net Margin (%)', 'description': 'Net Profit Margin', 'good_range': '>10%'},
        }
        
        summary_data = []
        
        for ratio_key, value in ratios.items():
            if ratio_key in ratio_definitions:
                definition = ratio_definitions[ratio_key]
                value = self.safe_number(value)
                
                # Format value
                if 'margin' in ratio_key or 'roe' in ratio_key or 'roce' in ratio_key:
                    formatted_value = f"{value:.1f}%"
                else:
                    formatted_value = f"{value:.2f}"
                
                # Determine status
                if ratio_key == 'pe_ratio':
                    status = "Good" if 10 <= value <= 20 else "Review"
                elif ratio_key == 'pb_ratio':
                    status = "Good" if 1 <= value <= 3 else "Review"
                elif ratio_key == 'debt_to_equity':
                    status = "Good" if value < 1.0 else "Review"
                elif ratio_key == 'current_ratio':
                    status = "Good" if value > 1.5 else "Review"
                elif 'margin' in ratio_key or 'roe' in ratio_key or 'roce' in ratio_key:
                    status = "Good" if value > 15 else "Review"
                else:
                    status = "Review"
                
                summary_data.append({
                    'Metric': definition['name'],
                    'Value': formatted_value,
                    'Good Range': definition['good_range'],
                    'Status': status,
                    'Description': definition['description']
                })
        
        return pd.DataFrame(summary_data)
    
    def calculate_intrinsic_value_dcf(self, free_cash_flows: List[float], terminal_growth_rate: float = 0.025, 
                                     discount_rate: float = 0.1, shares_outstanding: float = 1) -> Dict[str, Any]:
        """Simple DCF calculation for intrinsic value estimation"""
        
        if not free_cash_flows or len(free_cash_flows) < 2:
            return {'intrinsic_value_per_share': 0, 'methodology': 'Insufficient cash flow data'}
        
        # Clean and validate cash flows
        clean_fcfs = [self.safe_number(fcf) for fcf in free_cash_flows]
        
        # Calculate growth rate from historical FCF
        recent_fcf = clean_fcfs[0]
        older_fcf = clean_fcfs[-1]
        years = len(clean_fcfs) - 1
        
        if older_fcf > 0:
            historical_growth = ((recent_fcf / older_fcf) ** (1/years) - 1)
        else:
            historical_growth = 0.05
        
        # Use conservative growth
        growth_rate = min(historical_growth, 0.08)
        
        # Project FCF for next 5 years
        projected_fcf = []
        current_fcf = recent_fcf
        
        for year in range(1, 6):
            current_fcf = current_fcf * (1 + growth_rate)
            discounted_fcf = current_fcf / ((1 + discount_rate) ** year)
            projected_fcf.append(discounted_fcf)
        
        # Calculate terminal value
        terminal_fcf = current_fcf * (1 + terminal_growth_rate)
        terminal_value = terminal_fcf / (discount_rate - terminal_growth_rate)
        discounted_terminal_value = terminal_value / ((1 + discount_rate) ** 5)
        
        # Total enterprise value
        enterprise_value = sum(projected_fcf) + discounted_terminal_value
        
        # Intrinsic value per share
        shares_outstanding = self.safe_number(shares_outstanding, 1)
        intrinsic_value_per_share = enterprise_value / shares_outstanding
        
        return {
            'intrinsic_value_per_share': round(intrinsic_value_per_share, 2),
            'enterprise_value': round(enterprise_value, 2),
            'projected_growth_rate': round(growth_rate * 100, 2),
            'terminal_growth_rate': round(terminal_growth_rate * 100, 2),
            'discount_rate': round(discount_rate * 100, 2),
            'methodology': 'Simplified DCF model based on historical FCF trends'
        }