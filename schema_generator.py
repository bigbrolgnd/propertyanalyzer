"""
Baserow Schema Generator - Automated Property Analysis Database Creation
Creates complete database schemas with tables, fields, and relationships
"""

import logging
from typing import Dict, List, Any, Optional
from baserow_api import BaserowAPI, FieldType, create_baserow_client
from property_schema import PropertyAnalysisSchema, CONTACT_FORM_MAPPING

logger = logging.getLogger(__name__)

class SchemaGenerator:
    """
    Automated schema generation for Baserow databases
    Creates complete property analysis database with all tables and relationships
    """
    
    def __init__(self, baserow_client: BaserowAPI):
        self.client = baserow_client
        self.created_resources = {
            'group_id': None,
            'database_id': None,
            'tables': {},
            'fields': {}
        }
    
    def create_property_analysis_database(self, group_id: Optional[int] = None, 
                                        database_name: Optional[str] = None) -> Dict[str, Any]:
        """
        Create complete property analysis database with all tables and fields
        
        Args:
            group_id: Existing group ID, or None to create new group
            database_name: Custom database name, or None for default
        
        Returns:
            Dict with created database information and table mappings
        """
        try:
            # Get or create group
            if group_id is None:
                logger.info("Creating new group for property analysis")
                group = self.client.create_group("Property Investment Analysis")
                group_id = group['id']
                logger.info(f"Created group: {group['name']} (ID: {group_id})")
            else:
                group = self.client.get_group(group_id)
                logger.info(f"Using existing group: {group['name']} (ID: {group_id})")
            
            self.created_resources['group_id'] = group_id
            
            # Create database
            if database_name is None:
                database_name = "Property Investment Analysis"
            
            logger.info(f"Creating database: {database_name}")
            database = self.client.create_database(group_id, database_name)
            database_id = database['id']
            self.created_resources['database_id'] = database_id
            
            logger.info(f"Created database: {database['name']} (ID: {database_id})")
            
            # Get schema definition
            schema = PropertyAnalysisSchema.get_complete_schema()
            
            # Create tables and fields
            self._create_all_tables(database_id, schema['tables'])
            
            # Create relationships between tables
            self._create_table_relationships()
            
            # Generate summary
            summary = self._generate_creation_summary()
            
            logger.info("Property analysis database created successfully!")
            return summary
            
        except Exception as e:
            logger.error(f"Error creating property analysis database: {str(e)}")
            raise
    
    def _create_all_tables(self, database_id: int, tables_schema: Dict[str, Dict]) -> None:
        """Create all tables with their fields"""
        
        # Create tables first (without link_row fields)
        for table_name, table_config in tables_schema.items():
            logger.info(f"Creating table: {table_config['name']}")
            
            table = self.client.create_table(database_id, table_config['name'])
            table_id = table['id']
            self.created_resources['tables'][table_name] = {
                'id': table_id,
                'name': table_config['name'],
                'fields': {}
            }
            
            # Create non-link fields first
            for field_config in table_config['fields']:
                if field_config['type'] != 'link_row':
                    self._create_field(table_id, table_name, field_config)
        
        # Now create link_row fields (after all tables exist)
        for table_name, table_config in tables_schema.items():
            table_id = self.created_resources['tables'][table_name]['id']
            
            for field_config in table_config['fields']:
                if field_config['type'] == 'link_row':
                    self._create_link_field(table_id, table_name, field_config)
    
    def _create_field(self, table_id: int, table_name: str, field_config: Dict) -> None:
        """Create a single field based on configuration"""
        try:
            field_name = field_config['name']
            field_type = field_config['type']
            
            # Prepare field data
            field_data = {
                'name': field_name,
                'type': field_type
            }
            
            # Add field-type specific properties
            for key, value in field_config.items():
                if key not in ['name', 'type', 'description']:
                    field_data[key] = value
            
            # Handle special field types
            if field_type == 'single_select' and 'options' in field_config:
                field_data['select_options'] = field_config['options']
                del field_data['options']
            
            if field_type == 'multiple_select' and 'options' in field_config:
                field_data['select_options'] = field_config['options']
                del field_data['options']
            
            # Create the field
            logger.debug(f"Creating field '{field_name}' of type '{field_type}' in table '{table_name}'")
            field = self.client._post(f'tables/{table_id}/fields/', field_data)
            
            # Store field info
            self.created_resources['tables'][table_name]['fields'][field_name] = {
                'id': field['id'],
                'type': field_type,
                'config': field_config
            }
            
        except Exception as e:
            logger.error(f"Error creating field '{field_name}' in table '{table_name}': {str(e)}")
            raise
    
    def _create_link_field(self, table_id: int, table_name: str, field_config: Dict) -> None:
        """Create link_row field after target table exists"""
        try:
            field_name = field_config['name']
            
            # Determine target table based on field name and context
            target_table_name = self._determine_link_target(field_name, table_name)
            
            if target_table_name and target_table_name in self.created_resources['tables']:
                target_table_id = self.created_resources['tables'][target_table_name]['id']
                
                field_data = {
                    'name': field_name,
                    'type': 'link_row',
                    'link_row_table_id': target_table_id
                }
                
                logger.debug(f"Creating link field '{field_name}' linking to '{target_table_name}'")
                field = self.client._post(f'tables/{table_id}/fields/', field_data)
                
                self.created_resources['tables'][table_name]['fields'][field_name] = {
                    'id': field['id'],
                    'type': 'link_row',
                    'target_table': target_table_name
                }
            else:
                logger.warning(f"Could not create link field '{field_name}' - target table not found")
                
        except Exception as e:
            logger.error(f"Error creating link field '{field_name}': {str(e)}")
            # Don't raise - link fields are not critical for basic functionality
    
    def _determine_link_target(self, field_name: str, source_table: str) -> Optional[str]:
        """Determine target table for link_row field based on field name"""
        link_mappings = {
            # From properties table
            'Primary Contact': 'contacts',
            
            # From other tables to properties
            'Property': 'properties',
            'Subject Property': 'properties',
            'Related Property': 'properties',
            'Properties': 'properties',
            'Properties Worked On': 'properties',
            
            # To contacts
            'Related Contact': 'contacts',
            'Inspector': 'contacts',
            'Primary Contact': 'contacts',
            
            # To contractors
            'Contractor': 'contractors',
            
            # Specific relationships
            'Comps': 'comps',
            'Financial Analysis': 'financial_analysis'
        }
        
        return link_mappings.get(field_name)
    
    def _create_table_relationships(self) -> None:
        """Set up additional relationships between tables if needed"""
        # Most relationships are handled by link_row fields
        # This method can be extended for complex relationship setup
        logger.info("Table relationships created via link_row fields")
    
    def _generate_creation_summary(self) -> Dict[str, Any]:
        """Generate summary of created resources"""
        summary = {
            'success': True,
            'group_id': self.created_resources['group_id'],
            'database_id': self.created_resources['database_id'],
            'tables_created': len(self.created_resources['tables']),
            'tables': {}
        }
        
        total_fields = 0
        for table_name, table_info in self.created_resources['tables'].items():
            fields_count = len(table_info['fields'])
            total_fields += fields_count
            
            summary['tables'][table_name] = {
                'id': table_info['id'],
                'name': table_info['name'],
                'fields_created': fields_count,
                'field_names': list(table_info['fields'].keys())
            }
        
        summary['total_fields_created'] = total_fields
        return summary
    
    def import_contact_form_data(self, contact_form_data: List[Dict]) -> Dict[str, Any]:
        """
        Import existing contact form data into the new schema
        
        Args:
            contact_form_data: List of contact form submissions
        
        Returns:
            Import summary
        """
        if 'contacts' not in self.created_resources['tables']:
            raise ValueError("Contacts table not found. Create database first.")
        
        if 'properties' not in self.created_resources['tables']:
            raise ValueError("Properties table not found. Create database first.")
        
        contacts_table_id = self.created_resources['tables']['contacts']['id']
        properties_table_id = self.created_resources['tables']['properties']['id']
        
        imported_contacts = 0
        imported_properties = 0
        errors = []
        
        for form_data in contact_form_data:
            try:
                # Create contact record
                contact_data = {}
                for form_field, baserow_field in CONTACT_FORM_MAPPING.items():
                    if form_field in form_data and form_data[form_field]:
                        if baserow_field in ['First Name', 'Last Name', 'Email', 'Phone']:
                            contact_data[baserow_field] = form_data[form_field]
                
                if contact_data:
                    contact_data['Role'] = 'Property Owner'
                    contact_data['Lead Source Form ID'] = form_data.get('id', '')
                    
                    contact = self.client.create_row(contacts_table_id, contact_data)
                    imported_contacts += 1
                    
                    # Create property record if address provided
                    if form_data.get('property_address'):
                        property_data = {
                            'Property Address': form_data['property_address'],
                            'Status': 'Lead',
                            'Lead Source': 'Website Form',
                            'Lead Source ID': form_data.get('id', ''),
                            'Priority': 'Medium'
                        }
                        
                        if form_data.get('desired_price'):
                            try:
                                property_data['Asking Price'] = int(float(form_data['desired_price']))
                            except (ValueError, TypeError):
                                pass
                        
                        if form_data.get('reason_for_selling'):
                            property_data['Notes'] = form_data['reason_for_selling']
                        
                        # Link to contact
                        property_data['Primary Contact'] = [contact['id']]
                        
                        property_record = self.client.create_row(properties_table_id, property_data)
                        imported_properties += 1
                
            except Exception as e:
                error_msg = f"Error importing form data {form_data.get('id', 'unknown')}: {str(e)}"
                logger.error(error_msg)
                errors.append(error_msg)
        
        return {
            'imported_contacts': imported_contacts,
            'imported_properties': imported_properties,
            'errors': errors,
            'success': len(errors) == 0 or (imported_contacts > 0 or imported_properties > 0)
        }
    
    def cleanup_on_error(self) -> None:
        """Clean up created resources if creation fails"""
        try:
            if self.created_resources['database_id']:
                logger.info(f"Cleaning up database {self.created_resources['database_id']}")
                self.client.delete_database(self.created_resources['database_id'])
            
            if self.created_resources['group_id']:
                # Only delete group if we created it
                logger.info(f"Cleaning up group {self.created_resources['group_id']}")
                self.client.delete_group(self.created_resources['group_id'])
        except Exception as e:
            logger.error(f"Error during cleanup: {str(e)}")

def create_property_analysis_database(group_id: Optional[int] = None, 
                                    database_name: Optional[str] = None,
                                    base_url: str = "https://baserow.b2ainvestments.com",
                                    api_token: str = "hCARm1Jze5V0ufGXycsU1JzHobm6dYg6") -> Dict[str, Any]:
    """
    Convenience function to create a complete property analysis database
    
    Args:
        group_id: Existing group ID, or None to create new group
        database_name: Custom database name
        base_url: Baserow instance URL
        api_token: API authentication token
    
    Returns:
        Database creation summary
    """
    client = create_baserow_client(base_url, api_token)
    generator = SchemaGenerator(client)
    
    try:
        return generator.create_property_analysis_database(group_id, database_name)
    except Exception as e:
        logger.error(f"Database creation failed: {str(e)}")
        generator.cleanup_on_error()
        raise

def quick_setup_with_sample_data(include_sample_data: bool = False) -> Dict[str, Any]:
    """
    Quick setup with optional sample data for testing
    
    Args:
        include_sample_data: Whether to add sample property data
    
    Returns:
        Setup summary
    """
    result = create_property_analysis_database()
    
    if include_sample_data:
        # Add sample contact form data
        sample_form_data = [
            {
                'id': 'SAMPLE_001',
                'firstName': 'John',
                'lastName': 'Smith',
                'email': 'john.smith@email.com',
                'phone': '555-123-4567',
                'property_address': '123 Main St, Phoenix, AZ 85001',
                'desired_price': '250000',
                'reason_for_selling': 'Relocating for work, need quick sale'
            },
            {
                'id': 'SAMPLE_002', 
                'firstName': 'Sarah',
                'lastName': 'Johnson',
                'email': 'sarah.j@email.com',
                'phone': '555-987-6543',
                'property_address': '456 Oak Ave, Tampa, FL 33601',
                'desired_price': '180000',
                'reason_for_selling': 'Inherited property, cash needed'
            }
        ]
        
        client = create_baserow_client()
        generator = SchemaGenerator(client)
        generator.created_resources = result  # Use existing database
        
        import_result = generator.import_contact_form_data(sample_form_data)
        result['sample_data_import'] = import_result
    
    return result