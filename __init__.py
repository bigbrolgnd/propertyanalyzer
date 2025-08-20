"""
Baserow Property Analysis Integration
Automated property investment analysis database creation and management
"""

from .baserow_api import BaserowAPI, BaserowConfig, FieldType, create_baserow_client
from .property_schema import PropertyAnalysisSchema, CONTACT_FORM_MAPPING
from .schema_generator import SchemaGenerator, create_property_analysis_database, quick_setup_with_sample_data
from .contact_integration import ContactFormIntegrator, ContactFormData, create_contact_integrator

__version__ = "1.0.0"
__author__ = "B2A Investments Property Analysis System"

# Quick access functions
def quick_setup(include_sample_data: bool = False, 
               base_url: str = "https://baserow.b2ainvestments.com",
               api_token: str = "hCARm1Jze5V0ufGXycsU1JzHobm6dYg6"):
    """
    Quick setup of complete property analysis database
    
    Args:
        include_sample_data: Whether to include sample data for testing
        base_url: Baserow instance URL
        api_token: API authentication token
    
    Returns:
        Database creation summary
    """
    if include_sample_data:
        return quick_setup_with_sample_data(include_sample_data=True)
    else:
        return create_property_analysis_database(
            base_url=base_url,
            api_token=api_token
        )

def get_client(base_url: str = "https://baserow.b2ainvestments.com",
               api_token: str = "hCARm1Jze5V0ufGXycsU1JzHobm6dYg6") -> BaserowAPI:
    """Get configured Baserow API client"""
    return create_baserow_client(base_url, api_token)

def get_integrator(base_url: str = "https://baserow.b2ainvestments.com",
                  api_token: str = "hCARm1Jze5V0ufGXycsU1JzHobm6dYg6") -> ContactFormIntegrator:
    """Get configured contact form integrator"""
    return create_contact_integrator(base_url, api_token)

__all__ = [
    'BaserowAPI',
    'BaserowConfig', 
    'FieldType',
    'PropertyAnalysisSchema',
    'SchemaGenerator',
    'ContactFormIntegrator',
    'ContactFormData',
    'create_baserow_client',
    'create_property_analysis_database',
    'create_contact_integrator',
    'quick_setup',
    'get_client',
    'get_integrator',
    'CONTACT_FORM_MAPPING'
]