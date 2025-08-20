"""
Property Data Validation and Red Flag Detection
Prevents analysis errors from inflated or incorrect pricing data
"""

import logging
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass
from enum import Enum

logger = logging.getLogger(__name__)

class RedFlagLevel(Enum):
    """Red flag severity levels"""
    LOW = "Low"
    MEDIUM = "Medium" 
    HIGH = "High"
    CRITICAL = "Critical"

@dataclass
class RedFlag:
    """Red flag detection result"""
    level: RedFlagLevel
    category: str
    message: str
    recommendation: str
    impact: str

class PropertyValidator:
    """
    Validates property data and detects red flags in pricing and information
    """
    
    def __init__(self):
        self.red_flags = []
        
    def validate_property_data(self, property_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Comprehensive validation of property data with red flag detection
        
        Args:
            property_data: Dictionary containing property information
            
        Returns:
            Validation results with red flags and corrected analysis
        """
        self.red_flags = []
        
        # Extract key data points
        asking_price = self._safe_float(property_data.get('asking_price', 0))
        tax_assessment = self._safe_float(property_data.get('tax_assessment', 0))
        zillow_estimate = self._safe_float(property_data.get('zillow_estimate', tax_assessment))
        property_address = property_data.get('property_address', '')
        seller_reason = property_data.get('reason_for_selling', '')
        
        # Run validation checks
        self._check_price_variance(asking_price, tax_assessment, zillow_estimate)
        self._check_unrealistic_pricing(asking_price, property_address)
        self._check_seller_motivation_consistency(asking_price, seller_reason)
        self._check_data_completeness(property_data)
        
        # Determine realistic valuation
        realistic_value = self._calculate_realistic_value(asking_price, tax_assessment, zillow_estimate)
        
        # Generate corrected analysis
        corrected_analysis = self._generate_corrected_analysis(
            asking_price, realistic_value, property_data
        )
        
        return {
            'red_flags': [self._red_flag_to_dict(flag) for flag in self.red_flags],
            'validation_summary': self._generate_validation_summary(),
            'realistic_value': realistic_value,
            'corrected_analysis': corrected_analysis,
            'recommendation': self._generate_recommendation()
        }
    
    def _safe_float(self, value: Any) -> float:
        """Safely convert value to float"""
        try:
            if isinstance(value, str):
                # Remove non-numeric characters except decimal point
                clean_value = ''.join(c for c in value if c.isdigit() or c == '.')
                return float(clean_value) if clean_value else 0.0
            return float(value) if value else 0.0
        except (ValueError, TypeError):
            return 0.0
    
    def _check_price_variance(self, asking_price: float, tax_assessment: float, zillow_estimate: float) -> None:
        """Check for unrealistic price variance between data sources"""
        if tax_assessment > 0 and asking_price > 0:
            variance_ratio = asking_price / tax_assessment
            
            if variance_ratio > 3.0:  # Asking price >300% of assessment
                self.red_flags.append(RedFlag(
                    level=RedFlagLevel.CRITICAL,
                    category="Pricing",
                    message=f"Asking price is {variance_ratio:.0f}x the tax assessment ({asking_price:,.0f} vs {tax_assessment:,.0f})",
                    recommendation="Use tax assessment as baseline, not asking price",
                    impact="Analysis would be completely inaccurate"
                ))
            elif variance_ratio > 1.5:  # Asking price >150% of assessment
                self.red_flags.append(RedFlag(
                    level=RedFlagLevel.HIGH,
                    category="Pricing",
                    message=f"Asking price is {(variance_ratio-1)*100:.0f}% above tax assessment",
                    recommendation="Investigate reason for price difference",
                    impact="Significant overvaluation likely"
                ))
        
        if zillow_estimate > 0 and asking_price > 0 and zillow_estimate != tax_assessment:
            zillow_variance = asking_price / zillow_estimate
            if zillow_variance > 2.0:
                self.red_flags.append(RedFlag(
                    level=RedFlagLevel.HIGH,
                    category="Market Value",
                    message=f"Asking price significantly above market estimates",
                    recommendation="Use market estimates for analysis",
                    impact="Investment calculations will be inflated"
                ))
    
    def _check_unrealistic_pricing(self, asking_price: float, address: str) -> None:
        """Check for unrealistic pricing based on location and amount"""
        
        # Check for round numbers (often indicates inflated pricing)
        if asking_price > 0 and asking_price % 10000 == 0:
            self.red_flags.append(RedFlag(
                level=RedFlagLevel.MEDIUM,
                category="Pricing Pattern",
                message="Asking price is a round number, may indicate inflated pricing",
                recommendation="Seller may be testing market or fishing for offers",
                impact="Negotiation opportunity likely exists"
            ))
        
        # Check for extremely high prices in certain areas
        if asking_price > 500000:
            location_indicators = ['rd', 'drive', 'street', 'ave', 'court']
            if any(indicator in address.lower() for indicator in location_indicators):
                # This could be refined with actual market data
                self.red_flags.append(RedFlag(
                    level=RedFlagLevel.MEDIUM,
                    category="Market Analysis",
                    message="High asking price for address type, verify comparables",
                    recommendation="Research recent sales in immediate area",
                    impact="May indicate overpricing or unique property features"
                ))
    
    def _check_seller_motivation_consistency(self, asking_price: float, reason: str) -> None:
        """Check if seller motivation matches pricing strategy"""
        urgent_keywords = ['urgent', 'quickly', 'asap', 'need', 'must', 'job', 'relocat', 'divorce', 'death']
        reason_lower = reason.lower()
        
        is_motivated = any(keyword in reason_lower for keyword in urgent_keywords)
        
        if is_motivated and asking_price > 0:
            # Motivated sellers typically price competitively, not at premium
            self.red_flags.append(RedFlag(
                level=RedFlagLevel.MEDIUM,
                category="Seller Behavior",
                message="Seller claims urgency but pricing suggests otherwise",
                recommendation="Test seller motivation with lower offer",
                impact="Seller may not be as motivated as claimed"
            ))
    
    def _check_data_completeness(self, property_data: Dict[str, Any]) -> None:
        """Check for missing critical data points"""
        required_fields = ['property_address', 'asking_price']
        missing_fields = [field for field in required_fields if not property_data.get(field)]
        
        if missing_fields:
            self.red_flags.append(RedFlag(
                level=RedFlagLevel.HIGH,
                category="Data Quality",
                message=f"Missing required data: {', '.join(missing_fields)}",
                recommendation="Obtain missing information before analysis",
                impact="Analysis accuracy will be compromised"
            ))
        
        # Check for data that should be researched
        if not property_data.get('tax_assessment'):
            self.red_flags.append(RedFlag(
                level=RedFlagLevel.MEDIUM,
                category="Data Validation",
                message="No tax assessment data for validation",
                recommendation="Research tax records before proceeding",
                impact="Cannot validate asking price reasonableness"
            ))
    
    def _calculate_realistic_value(self, asking_price: float, tax_assessment: float, zillow_estimate: float) -> float:
        """Calculate realistic property value from available data sources"""
        
        # Prioritize data sources by reliability
        values = []
        
        if tax_assessment > 0:
            # Tax assessments are usually conservative, add 10-20% for market value
            market_value_from_tax = tax_assessment * 1.15
            values.append(('tax_assessment', market_value_from_tax, 0.4))  # 40% weight
        
        if zillow_estimate > 0 and zillow_estimate != tax_assessment:
            values.append(('zillow', zillow_estimate, 0.3))  # 30% weight
        
        if asking_price > 0:
            # Only use asking price if it's reasonable (within 150% of other estimates)
            if tax_assessment > 0:
                if asking_price / tax_assessment <= 1.5:
                    values.append(('asking', asking_price, 0.3))  # 30% weight
                # else: ignore unrealistic asking price
            else:
                # No other data, use asking price but flag it
                values.append(('asking', asking_price, 1.0))
        
        if not values:
            return 0.0
        
        # Calculate weighted average
        total_weight = sum(weight for _, _, weight in values)
        if total_weight == 0:
            return 0.0
        
        weighted_value = sum(value * weight for _, value, weight in values) / total_weight
        
        return weighted_value
    
    def _generate_corrected_analysis(self, asking_price: float, realistic_value: float, property_data: Dict) -> Dict:
        """Generate investment analysis based on realistic valuation"""
        
        if realistic_value <= 0:
            return {'error': 'Cannot generate analysis without valid property value'}
        
        # Conservative investment calculations
        arv = realistic_value * 1.1  # 10% above realistic value
        rehab_estimate = min(realistic_value * 0.15, 25000)  # 15% of value or $25k max
        closing_costs = realistic_value * 0.03  # 3% for closing costs
        
        # 70% rule calculation
        max_offer_70 = (arv * 0.7) - rehab_estimate - closing_costs
        
        # Rental analysis
        monthly_rent = realistic_value * 0.01  # 1% rule
        monthly_expenses = monthly_rent * 0.5   # 50% expense ratio
        net_cash_flow = monthly_rent - monthly_expenses
        
        # ROI calculations
        total_investment = max_offer_70 + rehab_estimate + closing_costs
        annual_cash_flow = net_cash_flow * 12
        cash_on_cash_return = (annual_cash_flow / total_investment * 100) if total_investment > 0 else 0
        cap_rate = (annual_cash_flow / realistic_value * 100) if realistic_value > 0 else 0
        
        return {
            'realistic_arv': arv,
            'estimated_rehab': rehab_estimate,
            'closing_costs': closing_costs,
            'max_offer_70_rule': max_offer_70,
            'offer_range': {
                'min': max_offer_70 * 0.8,
                'max': max_offer_70
            },
            'rental_analysis': {
                'monthly_rent': monthly_rent,
                'monthly_expenses': monthly_expenses,
                'net_cash_flow': net_cash_flow,
                'annual_cash_flow': annual_cash_flow
            },
            'returns': {
                'cash_on_cash_return': cash_on_cash_return,
                'cap_rate': cap_rate
            },
            'deal_quality': self._assess_deal_quality(asking_price, max_offer_70, cash_on_cash_return)
        }
    
    def _assess_deal_quality(self, asking_price: float, max_offer: float, cash_return: float) -> str:
        """Assess overall deal quality"""
        if max_offer <= 0:
            return "No Deal - Cannot meet investment criteria"
        
        if asking_price <= max_offer:
            if cash_return >= 12:
                return "Excellent - Great price and returns"
            elif cash_return >= 8:
                return "Good - Acceptable returns"
            else:
                return "Fair - Marginal returns"
        else:
            price_gap = ((asking_price - max_offer) / max_offer) * 100
            if price_gap <= 20:
                return "Negotiable - Close to target price"
            elif price_gap <= 50:
                return "Poor - Significant overpricing"
            else:
                return "No Deal - Severely overpriced"
    
    def _generate_validation_summary(self) -> Dict:
        """Generate summary of validation results"""
        critical_flags = len([f for f in self.red_flags if f.level == RedFlagLevel.CRITICAL])
        high_flags = len([f for f in self.red_flags if f.level == RedFlagLevel.HIGH])
        medium_flags = len([f for f in self.red_flags if f.level == RedFlagLevel.MEDIUM])
        
        if critical_flags > 0:
            overall_risk = "CRITICAL"
            recommendation = "DO NOT PROCEED without addressing critical issues"
        elif high_flags >= 2:
            overall_risk = "HIGH"
            recommendation = "PROCEED WITH EXTREME CAUTION"
        elif high_flags > 0 or medium_flags >= 3:
            overall_risk = "MEDIUM"
            recommendation = "INVESTIGATE further before proceeding"
        else:
            overall_risk = "LOW"
            recommendation = "PROCEED with standard due diligence"
        
        return {
            'total_red_flags': len(self.red_flags),
            'critical_flags': critical_flags,
            'high_flags': high_flags,
            'medium_flags': medium_flags,
            'overall_risk': overall_risk,
            'recommendation': recommendation
        }
    
    def _generate_recommendation(self) -> str:
        """Generate overall recommendation based on validation"""
        critical_flags = [f for f in self.red_flags if f.level == RedFlagLevel.CRITICAL]
        
        if critical_flags:
            return "PASS on this property - Critical data issues identified"
        
        high_flags = [f for f in self.red_flags if f.level == RedFlagLevel.HIGH]
        if len(high_flags) >= 2:
            return "INVESTIGATE further - Multiple high-risk factors present"
        
        return "PROCEED with corrected analysis and additional due diligence"
    
    def _red_flag_to_dict(self, flag: RedFlag) -> Dict:
        """Convert RedFlag object to dictionary"""
        return {
            'level': flag.level.value,
            'category': flag.category,
            'message': flag.message,
            'recommendation': flag.recommendation,
            'impact': flag.impact
        }

def validate_property(property_data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Convenience function to validate property data
    
    Args:
        property_data: Property information dictionary
        
    Returns:
        Validation results with red flags and corrected analysis
    """
    validator = PropertyValidator()
    return validator.validate_property_data(property_data)