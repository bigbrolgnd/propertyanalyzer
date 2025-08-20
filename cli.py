#!/usr/bin/env python3
"""
Baserow Property Analysis CLI
Command-line interface for automated schema creation and management
"""

import argparse
import json
import sys
import logging
from typing import Dict, Any, Optional
from pathlib import Path

from baserow_api import create_baserow_client, BaserowAPIError
from schema_generator import SchemaGenerator, create_property_analysis_database, quick_setup_with_sample_data
from property_schema import PropertyAnalysisSchema

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S'
)
logger = logging.getLogger(__name__)

class PropertyAnalysisCLI:
    """Command-line interface for Baserow property analysis automation"""
    
    def __init__(self):
        self.base_url = "https://baserow.b2ainvestments.com"
        self.api_token = "hCARm1Jze5V0ufGXycsU1JzHobm6dYg6"
        self.client = None
    
    def setup_client(self, base_url: Optional[str] = None, api_token: Optional[str] = None) -> None:
        """Initialize Baserow API client"""
        if base_url:
            self.base_url = base_url
        if api_token:
            self.api_token = api_token
        
        try:
            self.client = create_baserow_client(self.base_url, self.api_token)
            health = self.client.health_check()
            if health['status'] != 'healthy':
                raise BaserowAPIError(f"API health check failed: {health}")
            logger.info(f"Connected to Baserow at {self.base_url}")
        except Exception as e:
            logger.error(f"Failed to connect to Baserow: {str(e)}")
            sys.exit(1)
    
    def health_check(self) -> Dict[str, Any]:
        """Check API connectivity and return status"""
        self.setup_client()
        health = self.client.health_check()
        
        print(f"Baserow API Health Check")
        print(f"Status: {health['status']}")
        print(f"URL: {self.base_url}")
        print(f"Authenticated: {health.get('authenticated', False)}")
        
        if health['status'] == 'healthy':
            print(f"Groups available: {health.get('groups_count', 0)}")
        else:
            print(f"Error: {health.get('error', 'Unknown error')}")
            return health
        
        return health
    
    def list_resources(self) -> None:
        """List existing groups, databases, and tables"""
        self.setup_client()
        
        try:
            groups = self.client.list_groups()
            print(f"\nFound {len(groups)} groups:")
            
            for group in groups:
                print(f"\nGroup: {group['name']} (ID: {group['id']})")
                
                databases = self.client.list_databases(group['id'])
                if databases:
                    print(f"  Databases ({len(databases)}):")
                    for db in databases:
                        print(f"    - {db['name']} (ID: {db['id']})")
                        
                        tables = self.client.list_tables(db['id'])
                        if tables:
                            print(f"      Tables ({len(tables)}):")
                            for table in tables[:5]:  # Limit to first 5
                                print(f"        - {table['name']} (ID: {table['id']})")
                            if len(tables) > 5:
                                print(f"        ... and {len(tables) - 5} more")
                else:
                    print("    No databases found")
        
        except Exception as e:
            logger.error(f"Error listing resources: {str(e)}")
            sys.exit(1)
    
    def create_database(self, group_id: Optional[int] = None, 
                       database_name: Optional[str] = None,
                       include_sample: bool = False) -> Dict[str, Any]:
        """Create property analysis database"""
        self.setup_client()
        
        try:
            if include_sample:
                logger.info("Creating database with sample data...")
                result = quick_setup_with_sample_data(include_sample_data=True)
            else:
                logger.info("Creating property analysis database...")
                result = create_property_analysis_database(
                    group_id=group_id,
                    database_name=database_name,
                    base_url=self.base_url,
                    api_token=self.api_token
                )
            
            print(f"\n✅ Database created successfully!")
            print(f"Group ID: {result['group_id']}")
            print(f"Database ID: {result['database_id']}")
            print(f"Tables created: {result['tables_created']}")
            print(f"Total fields created: {result['total_fields_created']}")
            
            print(f"\nTables:")
            for table_name, table_info in result['tables'].items():
                print(f"  - {table_info['name']} (ID: {table_info['id']}) - {table_info['fields_created']} fields")
            
            if 'sample_data_import' in result:
                import_result = result['sample_data_import']
                print(f"\nSample data imported:")
                print(f"  - Contacts: {import_result['imported_contacts']}")
                print(f"  - Properties: {import_result['imported_properties']}")
                if import_result['errors']:
                    print(f"  - Errors: {len(import_result['errors'])}")
            
            print(f"\n🔗 Access your database at:")
            print(f"{self.base_url}/database/{result['database_id']}")
            
            return result
        
        except Exception as e:
            logger.error(f"Error creating database: {str(e)}")
            sys.exit(1)
    
    def import_contact_data(self, database_id: int, data_file: str) -> Dict[str, Any]:
        """Import contact form data from JSON file"""
        self.setup_client()
        
        try:
            # Load data from file
            data_path = Path(data_file)
            if not data_path.exists():
                raise FileNotFoundError(f"Data file not found: {data_file}")
            
            with open(data_path, 'r') as f:
                contact_data = json.load(f)
            
            if not isinstance(contact_data, list):
                raise ValueError("Data file must contain a JSON array of contact records")
            
            # Setup generator with existing database
            generator = SchemaGenerator(self.client)
            
            # Get existing database structure
            tables = self.client.list_tables(database_id)
            for table in tables:
                table_name = table['name'].lower().replace(' ', '_')
                generator.created_resources['tables'][table_name] = {
                    'id': table['id'],
                    'name': table['name'],
                    'fields': {}
                }
            
            generator.created_resources['database_id'] = database_id
            
            # Import data
            logger.info(f"Importing {len(contact_data)} contact records...")
            result = generator.import_contact_form_data(contact_data)
            
            print(f"\n✅ Import completed!")
            print(f"Contacts imported: {result['imported_contacts']}")
            print(f"Properties imported: {result['imported_properties']}")
            
            if result['errors']:
                print(f"\n⚠️  Errors encountered:")
                for error in result['errors'][:5]:  # Show first 5 errors
                    print(f"  - {error}")
                if len(result['errors']) > 5:
                    print(f"  ... and {len(result['errors']) - 5} more errors")
            
            return result
        
        except Exception as e:
            logger.error(f"Error importing contact data: {str(e)}")
            sys.exit(1)
    
    def show_schema(self) -> None:
        """Display the property analysis schema"""
        schema = PropertyAnalysisSchema.get_complete_schema()
        
        print(f"\n📋 Property Analysis Schema")
        print(f"Database: {schema['database_name']}")
        print(f"Description: {schema['description']}")
        print(f"Tables: {len(schema['tables'])}")
        
        for table_name, table_config in schema['tables'].items():
            print(f"\n📊 {table_config['name']}")
            print(f"   Description: {table_config['description']}")
            print(f"   Fields: {len(table_config['fields'])}")
            
            # Show key fields
            key_fields = [f for f in table_config['fields'][:5]]
            for field in key_fields:
                field_type = field['type']
                field_name = field['name']
                print(f"     - {field_name} ({field_type})")
            
            if len(table_config['fields']) > 5:
                print(f"     ... and {len(table_config['fields']) - 5} more fields")
    
    def export_schema(self, output_file: str) -> None:
        """Export schema to JSON file"""
        schema = PropertyAnalysisSchema.get_complete_schema()
        
        output_path = Path(output_file)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(output_path, 'w') as f:
            json.dump(schema, f, indent=2)
        
        print(f"✅ Schema exported to: {output_file}")
    
    def delete_database(self, database_id: int, confirm: bool = False) -> None:
        """Delete a database (with confirmation)"""
        self.setup_client()
        
        try:
            # Get database info
            database = self.client.get_database(database_id)
            
            if not confirm:
                response = input(f"⚠️  Delete database '{database['name']}' (ID: {database_id})? [y/N]: ")
                if response.lower() != 'y':
                    print("Deletion cancelled.")
                    return
            
            success = self.client.delete_database(database_id)
            if success:
                print(f"✅ Database '{database['name']}' deleted successfully.")
            else:
                print(f"❌ Failed to delete database.")
        
        except Exception as e:
            logger.error(f"Error deleting database: {str(e)}")
            sys.exit(1)

def main():
    """Main CLI entry point"""
    parser = argparse.ArgumentParser(
        description='Baserow Property Analysis Database Automation',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Check API connectivity
  python cli.py health
  
  # List existing resources
  python cli.py list
  
  # Create new database with sample data
  python cli.py create --sample
  
  # Create database in existing group
  python cli.py create --group-id 123 --name "My Properties"
  
  # Import contact form data
  python cli.py import --database-id 456 --data contacts.json
  
  # Show schema structure
  python cli.py schema
  
  # Export schema to file
  python cli.py export-schema --output property_schema.json
        """
    )
    
    parser.add_argument('--base-url', default="https://baserow.b2ainvestments.com",
                       help='Baserow instance URL')
    parser.add_argument('--api-token', default="hCARm1Jze5V0ufGXycsU1JzHobm6dYg6",
                       help='API authentication token')
    parser.add_argument('--verbose', '-v', action='store_true',
                       help='Enable verbose logging')
    
    subparsers = parser.add_subparsers(dest='command', help='Available commands')
    
    # Health check
    subparsers.add_parser('health', help='Check API connectivity')
    
    # List resources
    subparsers.add_parser('list', help='List groups, databases, and tables')
    
    # Create database
    create_parser = subparsers.add_parser('create', help='Create property analysis database')
    create_parser.add_argument('--group-id', type=int, help='Existing group ID')
    create_parser.add_argument('--name', help='Database name')
    create_parser.add_argument('--sample', action='store_true', 
                              help='Include sample data for testing')
    
    # Import data
    import_parser = subparsers.add_parser('import', help='Import contact form data')
    import_parser.add_argument('--database-id', type=int, required=True,
                              help='Target database ID')
    import_parser.add_argument('--data', required=True,
                              help='JSON file with contact data')
    
    # Show schema
    subparsers.add_parser('schema', help='Display schema structure')
    
    # Export schema
    export_parser = subparsers.add_parser('export-schema', help='Export schema to JSON')
    export_parser.add_argument('--output', required=True, help='Output file path')
    
    # Delete database
    delete_parser = subparsers.add_parser('delete', help='Delete database')
    delete_parser.add_argument('--database-id', type=int, required=True,
                              help='Database ID to delete')
    delete_parser.add_argument('--confirm', action='store_true',
                              help='Skip confirmation prompt')
    
    args = parser.parse_args()
    
    if args.verbose:
        logging.getLogger().setLevel(logging.DEBUG)
    
    if not args.command:
        parser.print_help()
        sys.exit(1)
    
    cli = PropertyAnalysisCLI()
    
    try:
        if args.command == 'health':
            cli.health_check()
        
        elif args.command == 'list':
            cli.list_resources()
        
        elif args.command == 'create':
            cli.create_database(
                group_id=args.group_id,
                database_name=args.name,
                include_sample=args.sample
            )
        
        elif args.command == 'import':
            cli.import_contact_data(args.database_id, args.data)
        
        elif args.command == 'schema':
            cli.show_schema()
        
        elif args.command == 'export-schema':
            cli.export_schema(args.output)
        
        elif args.command == 'delete':
            cli.delete_database(args.database_id, args.confirm)
        
    except KeyboardInterrupt:
        print("\n\nOperation cancelled by user.")
        sys.exit(1)
    except Exception as e:
        logger.error(f"Unexpected error: {str(e)}")
        sys.exit(1)

if __name__ == '__main__':
    main()