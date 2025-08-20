"""
Property Investment Analysis Schema for Baserow
Defines comprehensive database schema for real estate investment analysis
"""

from typing import Dict, List, Any
from dataclasses import dataclass
from enum import Enum

class PropertyStatus(Enum):
    """Property investment status options"""
    LEAD = "Lead"
    UNDER_REVIEW = "Under Review"
    ANALYZING = "Analyzing"
    OFFER_PENDING = "Offer Pending"
    UNDER_CONTRACT = "Under Contract"
    CLOSED = "Closed"
    PASSED = "Passed"
    FOLLOW_UP = "Follow Up"

class PropertyType(Enum):
    """Property type options"""
    SINGLE_FAMILY = "Single Family"
    MULTI_FAMILY = "Multi Family"
    CONDO = "Condo"
    TOWNHOUSE = "Townhouse"
    COMMERCIAL = "Commercial"
    LAND = "Land"
    MOBILE_HOME = "Mobile Home"
    OTHER = "Other"

class PropertyCondition(Enum):
    """Property condition ratings"""
    EXCELLENT = "Excellent"
    GOOD = "Good"
    FAIR = "Fair"
    POOR = "Poor"
    NEEDS_MAJOR_REPAIRS = "Needs Major Repairs"

class LeadSource(Enum):
    """Lead source options"""
    WEBSITE_FORM = "Website Form"
    DIRECT_MAIL = "Direct Mail"
    COLD_CALL = "Cold Call"
    REFERRAL = "Referral"
    FACEBOOK = "Facebook"
    GOOGLE_ADS = "Google Ads"
    BANDIT_SIGNS = "Bandit Signs"
    NETWORKING = "Networking"
    WHOLESALER = "Wholesaler"
    AGENT = "Real Estate Agent"
    OTHER = "Other"

class Priority(Enum):
    """Priority levels"""
    HIGH = "High"
    MEDIUM = "Medium"
    LOW = "Low"

@dataclass
class PropertyAnalysisSchema:
    """Complete property analysis database schema"""
    
    @staticmethod
    def get_complete_schema() -> Dict[str, Any]:
        """
        Returns the complete schema definition for property analysis database
        """
        return {
            "database_name": "Property Investment Analysis",
            "description": "Comprehensive property investment analysis and lead management system",
            "tables": {
                "properties": PropertyAnalysisSchema._get_properties_table(),
                "contacts": PropertyAnalysisSchema._get_contacts_table(),
                "financial_analysis": PropertyAnalysisSchema._get_financial_analysis_table(),
                "property_condition": PropertyAnalysisSchema._get_property_condition_table(),
                "market_analysis": PropertyAnalysisSchema._get_market_analysis_table(),
                "comps": PropertyAnalysisSchema._get_comps_table(),
                "inspections": PropertyAnalysisSchema._get_inspections_table(),
                "documents": PropertyAnalysisSchema._get_documents_table(),
                "tasks": PropertyAnalysisSchema._get_tasks_table(),
                "notes": PropertyAnalysisSchema._get_notes_table(),
                "offers": PropertyAnalysisSchema._get_offers_table(),
                "contractors": PropertyAnalysisSchema._get_contractors_table(),
                "rehab_estimates": PropertyAnalysisSchema._get_rehab_estimates_table()
            }
        }
    
    @staticmethod
    def _get_properties_table() -> Dict[str, Any]:
        """Main properties table schema"""
        return {
            "name": "Properties",
            "description": "Core property information and tracking",
            "fields": [
                {
                    "name": "Property Address",
                    "type": "text",
                    "description": "Full property address"
                },
                {
                    "name": "City",
                    "type": "text",
                    "description": "City name"
                },
                {
                    "name": "State",
                    "type": "text",
                    "description": "State abbreviation"
                },
                {
                    "name": "ZIP Code",
                    "type": "text",
                    "description": "ZIP/postal code"
                },
                {
                    "name": "County",
                    "type": "text",
                    "description": "County name"
                },
                {
                    "name": "APN/Parcel ID",
                    "type": "text",
                    "description": "Assessor's parcel number"
                },
                {
                    "name": "Property Type",
                    "type": "single_select",
                    "options": [{"value": prop.value, "color": "blue"} for prop in PropertyType]
                },
                {
                    "name": "Status",
                    "type": "single_select",
                    "options": [
                        {"value": PropertyStatus.LEAD.value, "color": "gray"},
                        {"value": PropertyStatus.UNDER_REVIEW.value, "color": "yellow"},
                        {"value": PropertyStatus.ANALYZING.value, "color": "orange"},
                        {"value": PropertyStatus.OFFER_PENDING.value, "color": "purple"},
                        {"value": PropertyStatus.UNDER_CONTRACT.value, "color": "blue"},
                        {"value": PropertyStatus.CLOSED.value, "color": "green"},
                        {"value": PropertyStatus.PASSED.value, "color": "red"},
                        {"value": PropertyStatus.FOLLOW_UP.value, "color": "yellow"}
                    ]
                },
                {
                    "name": "Priority",
                    "type": "single_select",
                    "options": [
                        {"value": Priority.HIGH.value, "color": "red"},
                        {"value": Priority.MEDIUM.value, "color": "orange"},
                        {"value": Priority.LOW.value, "color": "gray"}
                    ]
                },
                {
                    "name": "Bedrooms",
                    "type": "number",
                    "number_decimal_places": 0
                },
                {
                    "name": "Bathrooms",
                    "type": "number",
                    "number_decimal_places": 1
                },
                {
                    "name": "Square Feet",
                    "type": "number",
                    "number_decimal_places": 0
                },
                {
                    "name": "Lot Size (Acres)",
                    "type": "number",
                    "number_decimal_places": 2
                },
                {
                    "name": "Year Built",
                    "type": "number",
                    "number_decimal_places": 0
                },
                {
                    "name": "Lead Source",
                    "type": "single_select",
                    "options": [{"value": source.value, "color": "blue"} for source in LeadSource]
                },
                {
                    "name": "Lead Source ID",
                    "type": "text",
                    "description": "Reference ID from contact form or lead system"
                },
                {
                    "name": "Seller Motivation",
                    "type": "rating",
                    "max_value": 5,
                    "color": "red",
                    "style": "star"
                },
                {
                    "name": "Deal Potential",
                    "type": "rating",
                    "max_value": 5,
                    "color": "green",
                    "style": "star"
                },
                {
                    "name": "Asking Price",
                    "type": "number",
                    "number_decimal_places": 0,
                    "description": "Seller's asking price"
                },
                {
                    "name": "ARV (After Repair Value)",
                    "type": "number",
                    "number_decimal_places": 0
                },
                {
                    "name": "Purchase Price",
                    "type": "number",
                    "number_decimal_places": 0
                },
                {
                    "name": "Closing Date",
                    "type": "date",
                    "date_format": "US",
                    "date_include_time": False
                },
                {
                    "name": "Date Added",
                    "type": "created_on"
                },
                {
                    "name": "Last Updated",
                    "type": "last_modified"
                },
                {
                    "name": "Primary Contact",
                    "type": "link_row",
                    "description": "Link to main contact person"
                },
                {
                    "name": "Notes",
                    "type": "long_text",
                    "description": "General notes about the property"
                }
            ]
        }
    
    @staticmethod
    def _get_contacts_table() -> Dict[str, Any]:
        """Contacts/People table schema"""
        return {
            "name": "Contacts",
            "description": "People associated with properties (sellers, agents, etc.)",
            "fields": [
                {
                    "name": "First Name",
                    "type": "text"
                },
                {
                    "name": "Last Name",
                    "type": "text"
                },
                {
                    "name": "Full Name",
                    "type": "formula",
                    "formula": "CONCAT(field('First Name'), ' ', field('Last Name'))"
                },
                {
                    "name": "Email",
                    "type": "email"
                },
                {
                    "name": "Phone",
                    "type": "phone_number"
                },
                {
                    "name": "Role",
                    "type": "single_select",
                    "options": [
                        {"value": "Property Owner", "color": "blue"},
                        {"value": "Seller", "color": "green"},
                        {"value": "Real Estate Agent", "color": "purple"},
                        {"value": "Attorney", "color": "red"},
                        {"value": "Contractor", "color": "orange"},
                        {"value": "Inspector", "color": "yellow"},
                        {"value": "Lender", "color": "gray"},
                        {"value": "Other", "color": "dark_blue"}
                    ]
                },
                {
                    "name": "Company",
                    "type": "text"
                },
                {
                    "name": "Preferred Contact Method",
                    "type": "single_select",
                    "options": [
                        {"value": "Phone", "color": "blue"},
                        {"value": "Email", "color": "green"},
                        {"value": "Text", "color": "yellow"}
                    ]
                },
                {
                    "name": "Properties",
                    "type": "link_row",
                    "description": "Properties associated with this contact"
                },
                {
                    "name": "Lead Source Form ID",
                    "type": "text",
                    "description": "Original contact form submission ID"
                },
                {
                    "name": "Date Added",
                    "type": "created_on"
                },
                {
                    "name": "Last Contact",
                    "type": "date",
                    "date_format": "US",
                    "date_include_time": True
                },
                {
                    "name": "Notes",
                    "type": "long_text"
                }
            ]
        }
    
    @staticmethod
    def _get_financial_analysis_table() -> Dict[str, Any]:
        """Financial analysis table schema"""
        return {
            "name": "Financial Analysis",
            "description": "Detailed financial analysis for each property",
            "fields": [
                {
                    "name": "Property",
                    "type": "link_row",
                    "description": "Link to property record"
                },
                {
                    "name": "Analysis Date",
                    "type": "date",
                    "date_format": "US",
                    "date_include_time": False
                },
                {
                    "name": "Purchase Price",
                    "type": "number",
                    "number_decimal_places": 0
                },
                {
                    "name": "Rehab Costs",
                    "type": "number",
                    "number_decimal_places": 0
                },
                {
                    "name": "Closing Costs",
                    "type": "number",
                    "number_decimal_places": 0
                },
                {
                    "name": "Carrying Costs",
                    "type": "number",
                    "number_decimal_places": 0,
                    "description": "Monthly holding costs × months"
                },
                {
                    "name": "Total Investment",
                    "type": "formula",
                    "formula": "field('Purchase Price') + field('Rehab Costs') + field('Closing Costs') + field('Carrying Costs')"
                },
                {
                    "name": "ARV (After Repair Value)",
                    "type": "number",
                    "number_decimal_places": 0
                },
                {
                    "name": "Sale Price (Net)",
                    "type": "number",
                    "number_decimal_places": 0,
                    "description": "Expected sale price after all costs"
                },
                {
                    "name": "Selling Costs",
                    "type": "number",
                    "number_decimal_places": 0,
                    "description": "Agent commissions, title, etc."
                },
                {
                    "name": "Profit",
                    "type": "formula",
                    "formula": "field('Sale Price (Net)') - field('Total Investment') - field('Selling Costs')"
                },
                {
                    "name": "ROI %",
                    "type": "formula",
                    "formula": "ROUND((field('Profit') / field('Total Investment')) * 100, 2)"
                },
                {
                    "name": "70% Rule Value",
                    "type": "formula",
                    "formula": "ROUND(field('ARV (After Repair Value)') * 0.7 - field('Rehab Costs'), 0)"
                },
                {
                    "name": "MAO (Maximum Allowable Offer)",
                    "type": "number",
                    "number_decimal_places": 0
                },
                {
                    "name": "Monthly Rent Potential",
                    "type": "number",
                    "number_decimal_places": 0
                },
                {
                    "name": "Cap Rate %",
                    "type": "formula",
                    "formula": "ROUND(((field('Monthly Rent Potential') * 12) / field('Purchase Price')) * 100, 2)"
                },
                {
                    "name": "Cash Flow (Monthly)",
                    "type": "number",
                    "number_decimal_places": 0
                },
                {
                    "name": "Analysis Notes",
                    "type": "long_text"
                }
            ]
        }
    
    @staticmethod
    def _get_property_condition_table() -> Dict[str, Any]:
        """Property condition assessment table"""
        return {
            "name": "Property Condition",
            "description": "Detailed condition assessment of properties",
            "fields": [
                {
                    "name": "Property",
                    "type": "link_row"
                },
                {
                    "name": "Assessment Date",
                    "type": "date",
                    "date_format": "US",
                    "date_include_time": False
                },
                {
                    "name": "Overall Condition",
                    "type": "single_select",
                    "options": [
                        {"value": PropertyCondition.EXCELLENT.value, "color": "green"},
                        {"value": PropertyCondition.GOOD.value, "color": "yellow"},
                        {"value": PropertyCondition.FAIR.value, "color": "orange"},
                        {"value": PropertyCondition.POOR.value, "color": "red"},
                        {"value": PropertyCondition.NEEDS_MAJOR_REPAIRS.value, "color": "dark_red"}
                    ]
                },
                {
                    "name": "Roof Condition",
                    "type": "rating",
                    "max_value": 5,
                    "color": "blue",
                    "style": "star"
                },
                {
                    "name": "Foundation Condition",
                    "type": "rating",
                    "max_value": 5,
                    "color": "blue",
                    "style": "star"
                },
                {
                    "name": "Electrical System",
                    "type": "rating",
                    "max_value": 5,
                    "color": "blue",
                    "style": "star"
                },
                {
                    "name": "Plumbing System",
                    "type": "rating",
                    "max_value": 5,
                    "color": "blue",
                    "style": "star"
                },
                {
                    "name": "HVAC System",
                    "type": "rating",
                    "max_value": 5,
                    "color": "blue",
                    "style": "star"
                },
                {
                    "name": "Flooring Condition",
                    "type": "rating",
                    "max_value": 5,
                    "color": "blue",
                    "style": "star"
                },
                {
                    "name": "Kitchen Condition",
                    "type": "rating",
                    "max_value": 5,
                    "color": "blue",
                    "style": "star"
                },
                {
                    "name": "Bathrooms Condition",
                    "type": "rating",
                    "max_value": 5,
                    "color": "blue",
                    "style": "star"
                },
                {
                    "name": "Exterior/Siding",
                    "type": "rating",
                    "max_value": 5,
                    "color": "blue",
                    "style": "star"
                },
                {
                    "name": "Windows/Doors",
                    "type": "rating",
                    "max_value": 5,
                    "color": "blue",
                    "style": "star"
                },
                {
                    "name": "Major Issues",
                    "type": "long_text",
                    "description": "List of major repair issues found"
                },
                {
                    "name": "Estimated Repair Cost",
                    "type": "number",
                    "number_decimal_places": 0
                },
                {
                    "name": "Repair Priority",
                    "type": "single_select",
                    "options": [
                        {"value": "Immediate", "color": "red"},
                        {"value": "High", "color": "orange"},
                        {"value": "Medium", "color": "yellow"},
                        {"value": "Low", "color": "green"},
                        {"value": "Cosmetic", "color": "gray"}
                    ]
                },
                {
                    "name": "Inspector",
                    "type": "link_row",
                    "description": "Link to inspector contact"
                },
                {
                    "name": "Photos",
                    "type": "file"
                },
                {
                    "name": "Assessment Notes",
                    "type": "long_text"
                }
            ]
        }
    
    @staticmethod
    def _get_market_analysis_table() -> Dict[str, Any]:
        """Market analysis table schema"""
        return {
            "name": "Market Analysis",
            "description": "Market data and neighborhood analysis",
            "fields": [
                {
                    "name": "Property",
                    "type": "link_row"
                },
                {
                    "name": "Analysis Date",
                    "type": "date",
                    "date_format": "US",
                    "date_include_time": False
                },
                {
                    "name": "Neighborhood",
                    "type": "text"
                },
                {
                    "name": "School District",
                    "type": "text"
                },
                {
                    "name": "School Rating",
                    "type": "rating",
                    "max_value": 10,
                    "color": "green",
                    "style": "star"
                },
                {
                    "name": "Crime Rate",
                    "type": "single_select",
                    "options": [
                        {"value": "Very Low", "color": "green"},
                        {"value": "Low", "color": "yellow"},
                        {"value": "Average", "color": "orange"},
                        {"value": "High", "color": "red"},
                        {"value": "Very High", "color": "dark_red"}
                    ]
                },
                {
                    "name": "Median Home Price",
                    "type": "number",
                    "number_decimal_places": 0
                },
                {
                    "name": "Price per Sq Ft",
                    "type": "number",
                    "number_decimal_places": 0
                },
                {
                    "name": "Days on Market (Avg)",
                    "type": "number",
                    "number_decimal_places": 0
                },
                {
                    "name": "Market Trend",
                    "type": "single_select",
                    "options": [
                        {"value": "Appreciating", "color": "green"},
                        {"value": "Stable", "color": "yellow"},
                        {"value": "Declining", "color": "red"}
                    ]
                },
                {
                    "name": "Rental Demand",
                    "type": "rating",
                    "max_value": 5,
                    "color": "purple",
                    "style": "star"
                },
                {
                    "name": "Average Rent (Similar)",
                    "type": "number",
                    "number_decimal_places": 0
                },
                {
                    "name": "Vacancy Rate %",
                    "type": "number",
                    "number_decimal_places": 1
                },
                {
                    "name": "Employment Rate %",
                    "type": "number",
                    "number_decimal_places": 1
                },
                {
                    "name": "Population Growth %",
                    "type": "number",
                    "number_decimal_places": 1
                },
                {
                    "name": "Infrastructure Score",
                    "type": "rating",
                    "max_value": 5,
                    "color": "blue",
                    "style": "star",
                    "description": "Roads, utilities, transportation access"
                },
                {
                    "name": "Development Potential",
                    "type": "rating",
                    "max_value": 5,
                    "color": "orange",
                    "style": "star"
                },
                {
                    "name": "Zoning",
                    "type": "text"
                },
                {
                    "name": "Utilities Available",
                    "type": "multiple_select",
                    "options": [
                        {"value": "Water", "color": "blue"},
                        {"value": "Sewer", "color": "brown"},
                        {"value": "Electric", "color": "yellow"},
                        {"value": "Gas", "color": "orange"},
                        {"value": "Internet/Cable", "color": "purple"},
                        {"value": "Trash Collection", "color": "gray"}
                    ]
                },
                {
                    "name": "Market Notes",
                    "type": "long_text"
                }
            ]
        }
    
    @staticmethod
    def _get_comps_table() -> Dict[str, Any]:
        """Comparable sales table schema"""
        return {
            "name": "Comparable Sales",
            "description": "Recent comparable property sales",
            "fields": [
                {
                    "name": "Subject Property",
                    "type": "link_row",
                    "description": "Property being compared to"
                },
                {
                    "name": "Comp Address",
                    "type": "text"
                },
                {
                    "name": "Distance (Miles)",
                    "type": "number",
                    "number_decimal_places": 2
                },
                {
                    "name": "Sale Price",
                    "type": "number",
                    "number_decimal_places": 0
                },
                {
                    "name": "Sale Date",
                    "type": "date",
                    "date_format": "US",
                    "date_include_time": False
                },
                {
                    "name": "Square Feet",
                    "type": "number",
                    "number_decimal_places": 0
                },
                {
                    "name": "Price per Sq Ft",
                    "type": "formula",
                    "formula": "ROUND(field('Sale Price') / field('Square Feet'), 0)"
                },
                {
                    "name": "Bedrooms",
                    "type": "number",
                    "number_decimal_places": 0
                },
                {
                    "name": "Bathrooms",
                    "type": "number",
                    "number_decimal_places": 1
                },
                {
                    "name": "Year Built",
                    "type": "number",
                    "number_decimal_places": 0
                },
                {
                    "name": "Lot Size",
                    "type": "number",
                    "number_decimal_places": 2
                },
                {
                    "name": "Condition",
                    "type": "single_select",
                    "options": [
                        {"value": "Excellent", "color": "green"},
                        {"value": "Good", "color": "yellow"},
                        {"value": "Fair", "color": "orange"},
                        {"value": "Poor", "color": "red"}
                    ]
                },
                {
                    "name": "Adjustments Needed",
                    "type": "long_text",
                    "description": "Differences requiring price adjustments"
                },
                {
                    "name": "Adjusted Price",
                    "type": "number",
                    "number_decimal_places": 0
                },
                {
                    "name": "Data Source",
                    "type": "text",
                    "description": "MLS, public records, etc."
                },
                {
                    "name": "Notes",
                    "type": "long_text"
                }
            ]
        }
    
    @staticmethod
    def _get_inspections_table() -> Dict[str, Any]:
        """Property inspections table schema"""
        return {
            "name": "Inspections",
            "description": "Professional property inspections",
            "fields": [
                {
                    "name": "Property",
                    "type": "link_row"
                },
                {
                    "name": "Inspection Date",
                    "type": "date",
                    "date_format": "US",
                    "date_include_time": True
                },
                {
                    "name": "Inspection Type",
                    "type": "single_select",
                    "options": [
                        {"value": "General Home Inspection", "color": "blue"},
                        {"value": "Structural", "color": "red"},
                        {"value": "Electrical", "color": "yellow"},
                        {"value": "Plumbing", "color": "blue"},
                        {"value": "HVAC", "color": "orange"},
                        {"value": "Roof", "color": "brown"},
                        {"value": "Foundation", "color": "gray"},
                        {"value": "Pest/Termite", "color": "green"},
                        {"value": "Environmental", "color": "purple"}
                    ]
                },
                {
                    "name": "Inspector",
                    "type": "link_row",
                    "description": "Link to inspector contact"
                },
                {
                    "name": "Cost",
                    "type": "number",
                    "number_decimal_places": 0
                },
                {
                    "name": "Status",
                    "type": "single_select",
                    "options": [
                        {"value": "Scheduled", "color": "yellow"},
                        {"value": "In Progress", "color": "blue"},
                        {"value": "Completed", "color": "green"},
                        {"value": "Cancelled", "color": "red"}
                    ]
                },
                {
                    "name": "Overall Rating",
                    "type": "rating",
                    "max_value": 5,
                    "color": "green",
                    "style": "star"
                },
                {
                    "name": "Major Issues Found",
                    "type": "long_text"
                },
                {
                    "name": "Estimated Repair Costs",
                    "type": "number",
                    "number_decimal_places": 0
                },
                {
                    "name": "Report File",
                    "type": "file"
                },
                {
                    "name": "Photos",
                    "type": "file"
                },
                {
                    "name": "Follow-up Required",
                    "type": "boolean"
                },
                {
                    "name": "Notes",
                    "type": "long_text"
                }
            ]
        }
    
    @staticmethod
    def _get_documents_table() -> Dict[str, Any]:
        """Documents table schema"""
        return {
            "name": "Documents",
            "description": "Property-related documents and files",
            "fields": [
                {
                    "name": "Property",
                    "type": "link_row"
                },
                {
                    "name": "Document Name",
                    "type": "text"
                },
                {
                    "name": "Document Type",
                    "type": "single_select",
                    "options": [
                        {"value": "Contract", "color": "blue"},
                        {"value": "Deed", "color": "green"},
                        {"value": "Title Report", "color": "purple"},
                        {"value": "Inspection Report", "color": "orange"},
                        {"value": "Appraisal", "color": "yellow"},
                        {"value": "Photos", "color": "red"},
                        {"value": "Financial Statement", "color": "gray"},
                        {"value": "Permit", "color": "brown"},
                        {"value": "Insurance", "color": "blue"},
                        {"value": "Other", "color": "dark_blue"}
                    ]
                },
                {
                    "name": "File",
                    "type": "file"
                },
                {
                    "name": "Upload Date",
                    "type": "created_on"
                },
                {
                    "name": "Uploaded By",
                    "type": "text"
                },
                {
                    "name": "Description",
                    "type": "long_text"
                },
                {
                    "name": "Access Level",
                    "type": "single_select",
                    "options": [
                        {"value": "Public", "color": "green"},
                        {"value": "Internal Only", "color": "yellow"},
                        {"value": "Confidential", "color": "red"}
                    ]
                }
            ]
        }
    
    @staticmethod
    def _get_tasks_table() -> Dict[str, Any]:
        """Tasks and follow-ups table schema"""
        return {
            "name": "Tasks",
            "description": "Tasks and follow-up activities",
            "fields": [
                {
                    "name": "Task Name",
                    "type": "text"
                },
                {
                    "name": "Related Property",
                    "type": "link_row"
                },
                {
                    "name": "Related Contact",
                    "type": "link_row"
                },
                {
                    "name": "Task Type",
                    "type": "single_select",
                    "options": [
                        {"value": "Follow-up Call", "color": "blue"},
                        {"value": "Email", "color": "green"},
                        {"value": "Property Visit", "color": "orange"},
                        {"value": "Document Review", "color": "purple"},
                        {"value": "Research", "color": "yellow"},
                        {"value": "Analysis", "color": "red"},
                        {"value": "Meeting", "color": "gray"},
                        {"value": "Inspection", "color": "brown"}
                    ]
                },
                {
                    "name": "Priority",
                    "type": "single_select",
                    "options": [
                        {"value": "High", "color": "red"},
                        {"value": "Medium", "color": "orange"},
                        {"value": "Low", "color": "gray"}
                    ]
                },
                {
                    "name": "Due Date",
                    "type": "date",
                    "date_format": "US",
                    "date_include_time": True
                },
                {
                    "name": "Status",
                    "type": "single_select",
                    "options": [
                        {"value": "Not Started", "color": "gray"},
                        {"value": "In Progress", "color": "yellow"},
                        {"value": "Completed", "color": "green"},
                        {"value": "On Hold", "color": "orange"},
                        {"value": "Cancelled", "color": "red"}
                    ]
                },
                {
                    "name": "Assigned To",
                    "type": "text"
                },
                {
                    "name": "Created Date",
                    "type": "created_on"
                },
                {
                    "name": "Completed Date",
                    "type": "date",
                    "date_format": "US",
                    "date_include_time": True
                },
                {
                    "name": "Description",
                    "type": "long_text"
                },
                {
                    "name": "Result/Notes",
                    "type": "long_text"
                }
            ]
        }
    
    @staticmethod
    def _get_notes_table() -> Dict[str, Any]:
        """Notes and communications table schema"""
        return {
            "name": "Notes",
            "description": "Communication log and notes",
            "fields": [
                {
                    "name": "Related Property",
                    "type": "link_row"
                },
                {
                    "name": "Related Contact",
                    "type": "link_row"
                },
                {
                    "name": "Note Type",
                    "type": "single_select",
                    "options": [
                        {"value": "Phone Call", "color": "blue"},
                        {"value": "Email", "color": "green"},
                        {"value": "Text Message", "color": "yellow"},
                        {"value": "Meeting", "color": "purple"},
                        {"value": "Property Visit", "color": "orange"},
                        {"value": "General Note", "color": "gray"}
                    ]
                },
                {
                    "name": "Date/Time",
                    "type": "date",
                    "date_format": "US",
                    "date_include_time": True
                },
                {
                    "name": "Subject",
                    "type": "text"
                },
                {
                    "name": "Content",
                    "type": "long_text"
                },
                {
                    "name": "Created By",
                    "type": "text"
                },
                {
                    "name": "Follow-up Required",
                    "type": "boolean"
                },
                {
                    "name": "Follow-up Date",
                    "type": "date",
                    "date_format": "US",
                    "date_include_time": True
                },
                {
                    "name": "Tags",
                    "type": "multiple_select",
                    "options": [
                        {"value": "Important", "color": "red"},
                        {"value": "Urgent", "color": "orange"},
                        {"value": "Follow-up", "color": "yellow"},
                        {"value": "Decision Made", "color": "green"},
                        {"value": "Information Only", "color": "gray"}
                    ]
                }
            ]
        }
    
    @staticmethod
    def _get_offers_table() -> Dict[str, Any]:
        """Offers and negotiations table schema"""
        return {
            "name": "Offers",
            "description": "Purchase offers and negotiations",
            "fields": [
                {
                    "name": "Property",
                    "type": "link_row"
                },
                {
                    "name": "Offer Date",
                    "type": "date",
                    "date_format": "US",
                    "date_include_time": False
                },
                {
                    "name": "Offer Amount",
                    "type": "number",
                    "number_decimal_places": 0
                },
                {
                    "name": "Offer Type",
                    "type": "single_select",
                    "options": [
                        {"value": "Cash", "color": "green"},
                        {"value": "Financed", "color": "blue"},
                        {"value": "Creative Financing", "color": "purple"}
                    ]
                },
                {
                    "name": "Status",
                    "type": "single_select",
                    "options": [
                        {"value": "Draft", "color": "gray"},
                        {"value": "Submitted", "color": "yellow"},
                        {"value": "Under Review", "color": "blue"},
                        {"value": "Countered", "color": "orange"},
                        {"value": "Accepted", "color": "green"},
                        {"value": "Rejected", "color": "red"},
                        {"value": "Withdrawn", "color": "purple"}
                    ]
                },
                {
                    "name": "Closing Date",
                    "type": "date",
                    "date_format": "US",
                    "date_include_time": False
                },
                {
                    "name": "Contingencies",
                    "type": "multiple_select",
                    "options": [
                        {"value": "Inspection", "color": "blue"},
                        {"value": "Financing", "color": "green"},
                        {"value": "Appraisal", "color": "yellow"},
                        {"value": "Title", "color": "purple"},
                        {"value": "Survey", "color": "orange"}
                    ]
                },
                {
                    "name": "Earnest Money",
                    "type": "number",
                    "number_decimal_places": 0
                },
                {
                    "name": "Response Due Date",
                    "type": "date",
                    "date_format": "US",
                    "date_include_time": True
                },
                {
                    "name": "Counter Offer Amount",
                    "type": "number",
                    "number_decimal_places": 0
                },
                {
                    "name": "Final Negotiated Price",
                    "type": "number",
                    "number_decimal_places": 0
                },
                {
                    "name": "Contract File",
                    "type": "file"
                },
                {
                    "name": "Notes",
                    "type": "long_text"
                }
            ]
        }
    
    @staticmethod
    def _get_contractors_table() -> Dict[str, Any]:
        """Contractors and service providers table schema"""
        return {
            "name": "Contractors",
            "description": "Contractors and service providers",
            "fields": [
                {
                    "name": "Company Name",
                    "type": "text"
                },
                {
                    "name": "Contact Person",
                    "type": "text"
                },
                {
                    "name": "Phone",
                    "type": "phone_number"
                },
                {
                    "name": "Email",
                    "type": "email"
                },
                {
                    "name": "Specialty",
                    "type": "single_select",
                    "options": [
                        {"value": "General Contractor", "color": "blue"},
                        {"value": "Electrical", "color": "yellow"},
                        {"value": "Plumbing", "color": "blue"},
                        {"value": "HVAC", "color": "orange"},
                        {"value": "Roofing", "color": "brown"},
                        {"value": "Flooring", "color": "gray"},
                        {"value": "Painting", "color": "green"},
                        {"value": "Landscaping", "color": "green"},
                        {"value": "Appliance Repair", "color": "purple"},
                        {"value": "Cleaning", "color": "yellow"}
                    ]
                },
                {
                    "name": "Service Area",
                    "type": "text"
                },
                {
                    "name": "Rating",
                    "type": "rating",
                    "max_value": 5,
                    "color": "green",
                    "style": "star"
                },
                {
                    "name": "Hourly Rate",
                    "type": "number",
                    "number_decimal_places": 0
                },
                {
                    "name": "Licensed",
                    "type": "boolean"
                },
                {
                    "name": "Insured",
                    "type": "boolean"
                },
                {
                    "name": "Availability",
                    "type": "single_select",
                    "options": [
                        {"value": "Available", "color": "green"},
                        {"value": "Busy", "color": "yellow"},
                        {"value": "Not Available", "color": "red"}
                    ]
                },
                {
                    "name": "Last Used",
                    "type": "date",
                    "date_format": "US",
                    "date_include_time": False
                },
                {
                    "name": "Properties Worked On",
                    "type": "link_row"
                },
                {
                    "name": "Notes",
                    "type": "long_text"
                }
            ]
        }
    
    @staticmethod
    def _get_rehab_estimates_table() -> Dict[str, Any]:
        """Rehab cost estimates table schema"""
        return {
            "name": "Rehab Estimates",
            "description": "Detailed rehab cost estimates",
            "fields": [
                {
                    "name": "Property",
                    "type": "link_row"
                },
                {
                    "name": "Estimate Date",
                    "type": "date",
                    "date_format": "US",
                    "date_include_time": False
                },
                {
                    "name": "Category",
                    "type": "single_select",
                    "options": [
                        {"value": "Roofing", "color": "brown"},
                        {"value": "Foundation", "color": "gray"},
                        {"value": "Electrical", "color": "yellow"},
                        {"value": "Plumbing", "color": "blue"},
                        {"value": "HVAC", "color": "orange"},
                        {"value": "Flooring", "color": "green"},
                        {"value": "Kitchen", "color": "red"},
                        {"value": "Bathroom", "color": "purple"},
                        {"value": "Painting", "color": "green"},
                        {"value": "Exterior", "color": "blue"},
                        {"value": "Windows/Doors", "color": "brown"},
                        {"value": "Appliances", "color": "gray"},
                        {"value": "Landscaping", "color": "green"}
                    ]
                },
                {
                    "name": "Work Description",
                    "type": "text"
                },
                {
                    "name": "Estimated Cost",
                    "type": "number",
                    "number_decimal_places": 0
                },
                {
                    "name": "Contractor",
                    "type": "link_row"
                },
                {
                    "name": "Timeline (Days)",
                    "type": "number",
                    "number_decimal_places": 0
                },
                {
                    "name": "Priority",
                    "type": "single_select",
                    "options": [
                        {"value": "Critical", "color": "red"},
                        {"value": "High", "color": "orange"},
                        {"value": "Medium", "color": "yellow"},
                        {"value": "Low", "color": "green"},
                        {"value": "Optional", "color": "gray"}
                    ]
                },
                {
                    "name": "Status",
                    "type": "single_select",
                    "options": [
                        {"value": "Estimate", "color": "yellow"},
                        {"value": "Approved", "color": "green"},
                        {"value": "In Progress", "color": "blue"},
                        {"value": "Completed", "color": "green"},
                        {"value": "On Hold", "color": "orange"}
                    ]
                },
                {
                    "name": "Actual Cost",
                    "type": "number",
                    "number_decimal_places": 0
                },
                {
                    "name": "Variance",
                    "type": "formula",
                    "formula": "field('Actual Cost') - field('Estimated Cost')"
                },
                {
                    "name": "Notes",
                    "type": "long_text"
                }
            ]
        }

# Contact form field mapping
CONTACT_FORM_MAPPING = {
    "id": "Lead Source ID",
    "email": "Email", 
    "firstName": "First Name",
    "lastName": "Last Name",
    "phone": "Phone",
    "property_address": "Property Address",
    "desired_price": "Asking Price",
    "reason_for_selling": "Notes"
}