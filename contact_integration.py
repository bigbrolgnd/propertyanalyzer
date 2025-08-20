"""
Contact Form Integration for Baserow Property Analysis
Maps existing contact form data to comprehensive property analysis schema
"""

import logging
from typing import Dict, List, Any, Optional, Union
from dataclasses import dataclass
from datetime import datetime
import re

from baserow_api import BaserowAPI, create_baserow_client
from property_schema import CONTACT_FORM_MAPPING

logger = logging.getLogger(__name__)

@dataclass
class ContactFormData:
    """Structured contact form data"""
    id: str
    email: str
    first_name: str
    last_name: str
    phone: str
    property_address: str
    desired_price: Optional[Union[str, int, float]]
    reason_for_selling: str
    submission_date: Optional[datetime] = None
    lead_source: str = "Website Form"
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'ContactFormData':
        """Create ContactFormData from dictionary"""
        return cls(
            id=str(data.get('id', '')),
            email=data.get('email', ''),
            first_name=data.get('firstName', ''),
            last_name=data.get('lastName', ''),
            phone=data.get('phone', ''),
            property_address=data.get('property_address', ''),
            desired_price=data.get('desired_price'),
            reason_for_selling=data.get('reason_for_selling', ''),
            submission_date=data.get('submission_date'),
            lead_source=data.get('lead_source', 'Website Form')
        )

class ContactFormIntegrator:
    """
    Integrates existing contact form data with property analysis schema
    Handles data transformation, validation, and enhancement
    """
    
    def __init__(self, baserow_client: BaserowAPI):
        self.client = baserow_client
        self.property_types_mapping = {
            'single family': 'Single Family',
            'single-family': 'Single Family',
            'house': 'Single Family',
            'home': 'Single Family',
            'multi family': 'Multi Family',
            'multi-family': 'Multi Family',
            'duplex': 'Multi Family',
            'triplex': 'Multi Family',
            'fourplex': 'Multi Family',
            'condo': 'Condo',
            'condominium': 'Condo',
            'townhouse': 'Townhouse',
            'townhome': 'Townhouse',
            'land': 'Land',
            'lot': 'Land',
            'commercial': 'Commercial',
            'mobile': 'Mobile Home',
            'manufactured': 'Mobile Home'
        }
    
    def enhance_contact_data(self, contact_data: ContactFormData) -> Dict[str, Any]:
        """
        Enhance basic contact form data with analysis-ready information
        
        Args:
            contact_data: Basic contact form submission
            
        Returns:
            Enhanced contact data ready for Baserow
        """
        enhanced = {
            # Basic contact info
            'First Name': contact_data.first_name,
            'Last Name': contact_data.last_name,
            'Email': contact_data.email,
            'Phone': self._format_phone(contact_data.phone),
            'Role': 'Property Owner',
            'Lead Source Form ID': contact_data.id,
            'Preferred Contact Method': self._determine_contact_method(contact_data),
            'Notes': contact_data.reason_for_selling
        }
        
        # Add submission date if available
        if contact_data.submission_date:
            enhanced['Last Contact'] = contact_data.submission_date.isoformat()
        
        return {k: v for k, v in enhanced.items() if v}  # Remove empty values
    
    def enhance_property_data(self, contact_data: ContactFormData) -> Dict[str, Any]:
        """
        Create enhanced property record from contact form data
        
        Args:
            contact_data: Basic contact form submission
            
        Returns:
            Enhanced property data ready for Baserow
        """
        if not contact_data.property_address:
            return {}
        
        # Parse address components
        address_parts = self._parse_address(contact_data.property_address)
        
        enhanced = {
            'Property Address': contact_data.property_address,
            'Status': 'Lead',
            'Lead Source': contact_data.lead_source,
            'Lead Source ID': contact_data.id,
            'Priority': self._determine_priority(contact_data),
            'Seller Motivation': self._assess_motivation(contact_data.reason_for_selling),
            'Deal Potential': 3,  # Default medium potential
            'Notes': contact_data.reason_for_selling
        }
        
        # Add parsed address components
        enhanced.update(address_parts)
        
        # Add asking price if provided
        if contact_data.desired_price:
            price = self._parse_price(contact_data.desired_price)
            if price:
                enhanced['Asking Price'] = price
        
        # Try to determine property type from address or notes
        property_type = self._guess_property_type(contact_data)
        if property_type:
            enhanced['Property Type'] = property_type
        
        return {k: v for k, v in enhanced.items() if v}  # Remove empty values
    
    def _format_phone(self, phone: str) -> str:
        """Format phone number consistently"""
        if not phone:
            return ""
        
        # Remove all non-digit characters
        digits = re.sub(r'\D', '', phone)
        
        # Format as (XXX) XXX-XXXX if 10 digits
        if len(digits) == 10:
            return f"({digits[:3]}) {digits[3:6]}-{digits[6:]}"
        elif len(digits) == 11 and digits[0] == '1':
            return f"({digits[1:4]}) {digits[4:7]}-{digits[7:]}"
        else:
            return phone  # Return original if can't format
    
    def _determine_contact_method(self, contact_data: ContactFormData) -> str:
        """Determine preferred contact method based on available info"""
        if contact_data.phone and contact_data.email:
            return "Phone"  # Default to phone if both available
        elif contact_data.phone:
            return "Phone"
        elif contact_data.email:
            return "Email"
        else:
            return "Email"
    
    def _parse_address(self, address: str) -> Dict[str, str]:
        """Parse address into components"""
        if not address:
            return {}
        
        components = {}
        
        # Try to extract ZIP code
        zip_match = re.search(r'\b(\d{5}(-\d{4})?)\b', address)
        if zip_match:
            components['ZIP Code'] = zip_match.group(1)
        
        # Try to extract state (2-letter abbreviation)
        state_match = re.search(r'\b([A-Z]{2})\b', address.upper())
        if state_match:
            components['State'] = state_match.group(1)
        
        # Try to extract city (word before state)
        if state_match:
            city_pattern = r',\s*([^,]+?)\s+' + re.escape(state_match.group(1))
            city_match = re.search(city_pattern, address, re.IGNORECASE)
            if city_match:
                components['City'] = city_match.group(1).strip()
        
        return components
    
    def _determine_priority(self, contact_data: ContactFormData) -> str:
        """Determine lead priority based on available information"""
        reasons = contact_data.reason_for_selling.lower()
        
        # High priority keywords
        high_priority_keywords = [
            'urgent', 'asap', 'quickly', 'fast', 'immediate', 'foreclosure',
            'divorce', 'death', 'estate', 'job loss', 'relocating', 'military',
            'financial', 'behind on payments', 'cash needed'
        ]
        
        # Low priority keywords  
        low_priority_keywords = [
            'maybe', 'thinking', 'considering', 'might', 'possibly',
            'in the future', 'eventually'
        ]
        
        if any(keyword in reasons for keyword in high_priority_keywords):
            return 'High'
        elif any(keyword in reasons for keyword in low_priority_keywords):
            return 'Low'
        else:
            return 'Medium'
    
    def _assess_motivation(self, reason: str) -> int:
        """Assess seller motivation on 1-5 scale"""
        if not reason:
            return 3
        
        reason_lower = reason.lower()
        
        # High motivation (4-5)
        if any(keyword in reason_lower for keyword in [
            'urgent', 'asap', 'foreclosure', 'divorce', 'death', 'estate',
            'financial hardship', 'job loss', 'behind on payments', 'cash needed',
            'relocating', 'military'
        ]):
            return 5
        
        # Medium-high motivation (3-4)
        elif any(keyword in reason_lower for keyword in [
            'quickly', 'fast', 'moving', 'downsize', 'upgrade', 'retire'
        ]):
            return 4
        
        # Low motivation (1-2)
        elif any(keyword in reason_lower for keyword in [
            'maybe', 'thinking', 'considering', 'might', 'testing',
            'curious', 'in the future'
        ]):
            return 2
        
        # Medium motivation (default)
        else:
            return 3
    
    def _parse_price(self, price_str: Union[str, int, float]) -> Optional[int]:
        """Parse price string into integer"""
        if not price_str:
            return None
        
        if isinstance(price_str, (int, float)):
            return int(price_str)
        
        if isinstance(price_str, str):
            # Remove non-digit characters except decimal point
            clean_price = re.sub(r'[^\d.]', '', price_str)
            try:
                return int(float(clean_price))
            except (ValueError, TypeError):
                return None
        
        return None
    
    def _guess_property_type(self, contact_data: ContactFormData) -> Optional[str]:
        """Try to guess property type from address or notes"""
        text_to_check = (contact_data.property_address + " " + contact_data.reason_for_selling).lower()
        
        for keyword, property_type in self.property_types_mapping.items():
            if keyword in text_to_check:
                return property_type
        
        return None
    
    def bulk_import_contact_forms(self, contact_forms: List[Dict[str, Any]], 
                                database_id: int, create_properties: bool = True) -> Dict[str, Any]:
        """
        Import multiple contact form submissions
        
        Args:
            contact_forms: List of contact form data dictionaries
            database_id: Target database ID
            create_properties: Whether to create property records
            
        Returns:
            Import summary with counts and errors
        """
        # Get table IDs
        tables = self.client.list_tables(database_id)
        table_map = {table['name']: table['id'] for table in tables}
        
        contacts_table_id = table_map.get('Contacts')
        properties_table_id = table_map.get('Properties')
        
        if not contacts_table_id:
            raise ValueError("Contacts table not found in database")
        
        if create_properties and not properties_table_id:
            raise ValueError("Properties table not found in database")
        
        imported_contacts = 0
        imported_properties = 0
        errors = []
        property_contact_links = []  # Track for linking later
        
        for form_dict in contact_forms:
            try:
                contact_data = ContactFormData.from_dict(form_dict)
                
                # Create enhanced contact record
                enhanced_contact = self.enhance_contact_data(contact_data)
                
                if enhanced_contact:
                    contact_record = self.client.create_row(contacts_table_id, enhanced_contact)
                    imported_contacts += 1
                    
                    # Create property record if requested and address provided
                    if create_properties and contact_data.property_address:
                        enhanced_property = self.enhance_property_data(contact_data)
                        
                        if enhanced_property:
                            # Link to contact (assuming link field exists)
                            enhanced_property['Primary Contact'] = [contact_record['id']]
                            
                            property_record = self.client.create_row(properties_table_id, enhanced_property)
                            imported_properties += 1
                            
                            property_contact_links.append({
                                'property_id': property_record['id'],
                                'contact_id': contact_record['id'],
                                'form_id': contact_data.id
                            })
                
            except Exception as e:
                error_msg = f"Error importing form {form_dict.get('id', 'unknown')}: {str(e)}"
                logger.error(error_msg)
                errors.append(error_msg)
        
        return {
            'imported_contacts': imported_contacts,
            'imported_properties': imported_properties,
            'errors': errors,
            'property_contact_links': property_contact_links,
            'success': len(errors) == 0 or (imported_contacts > 0)
        }
    
    def sync_contact_form(self, form_data: Dict[str, Any], database_id: int) -> Dict[str, Any]:
        """
        Sync a single contact form submission to Baserow
        This can be used for real-time integration
        
        Args:
            form_data: Single contact form submission
            database_id: Target database ID
            
        Returns:
            Sync result with created record IDs
        """
        contact_data = ContactFormData.from_dict(form_data)
        
        # Get table IDs
        tables = self.client.list_tables(database_id)
        table_map = {table['name']: table['id'] for table in tables}
        
        result = {
            'contact_id': None,
            'property_id': None,
            'errors': []
        }
        
        try:
            # Create contact
            enhanced_contact = self.enhance_contact_data(contact_data)
            if enhanced_contact:
                contact_record = self.client.create_row(table_map['Contacts'], enhanced_contact)
                result['contact_id'] = contact_record['id']
            
            # Create property if address provided
            if contact_data.property_address:
                enhanced_property = self.enhance_property_data(contact_data)
                if enhanced_property and result['contact_id']:
                    enhanced_property['Primary Contact'] = [result['contact_id']]
                    property_record = self.client.create_row(table_map['Properties'], enhanced_property)
                    result['property_id'] = property_record['id']
        
        except Exception as e:
            error_msg = f"Error syncing form {contact_data.id}: {str(e)}"
            result['errors'].append(error_msg)
            logger.error(error_msg)
        
        return result

def create_contact_integrator(base_url: str = "https://baserow.b2ainvestments.com",
                            api_token: str = "hCARm1Jze5V0ufGXycsU1JzHobm6dYg6") -> ContactFormIntegrator:
    """Create contact form integrator with default configuration"""
    client = create_baserow_client(base_url, api_token)
    return ContactFormIntegrator(client)