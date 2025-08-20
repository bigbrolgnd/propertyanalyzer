#!/usr/bin/env python3
"""
Test System for Baserow Property Analysis Integration
Validates API connectivity and basic functionality
"""

import sys
import json
import logging
from pathlib import Path

# Add current directory to path for imports
sys.path.insert(0, str(Path(__file__).parent))

from baserow_api import create_baserow_client, BaserowAPIError
from schema_generator import create_property_analysis_database
from contact_integration import create_contact_integrator

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def test_api_connectivity():
    """Test basic API connectivity"""
    print("🔍 Testing API connectivity...")
    
    try:
        client = create_baserow_client()
        health = client.health_check()
        
        if health['status'] == 'healthy':
            print(f"✅ API connection successful!")
            print(f"   - URL: https://baserow.b2ainvestments.com")
            print(f"   - Groups available: {health.get('groups_count', 0)}")
            return True
        else:
            print(f"❌ API health check failed: {health}")
            return False
            
    except Exception as e:
        print(f"❌ API connection failed: {str(e)}")
        return False

def test_list_resources():
    """Test listing existing resources"""
    print("\n📋 Testing resource listing...")
    
    try:
        client = create_baserow_client()
        groups = client.list_groups()
        
        print(f"✅ Found {len(groups)} groups:")
        for group in groups[:3]:  # Show first 3 groups
            print(f"   - {group['name']} (ID: {group['id']})")
            
            databases = client.list_databases(group['id'])
            if databases:
                print(f"     Databases: {len(databases)}")
                for db in databases[:2]:  # Show first 2 databases
                    print(f"       - {db['name']} (ID: {db['id']})")
        
        return True
        
    except Exception as e:
        print(f"❌ Failed to list resources: {str(e)}")
        return False

def test_create_test_database():
    """Test creating a small test database"""
    print("\n🏗️  Testing database creation...")
    
    try:
        # Create test database with limited schema
        result = create_property_analysis_database(
            database_name="Test Property Analysis - DELETE ME"
        )
        
        print(f"✅ Test database created successfully!")
        print(f"   - Database ID: {result['database_id']}")
        print(f"   - Tables created: {result['tables_created']}")
        print(f"   - Total fields: {result['total_fields_created']}")
        
        # Return database info for cleanup
        return result
        
    except Exception as e:
        print(f"❌ Failed to create test database: {str(e)}")
        return None

def test_sample_data_import(database_info):
    """Test importing sample contact form data"""
    if not database_info:
        print("\n⚠️  Skipping data import test (no database)")
        return False
    
    print("\n📥 Testing sample data import...")
    
    try:
        # Create sample contact form data
        sample_data = [
            {
                'id': 'TEST_001',
                'firstName': 'John',
                'lastName': 'Doe',
                'email': 'john.doe@example.com',
                'phone': '5551234567',
                'property_address': '123 Test St, Phoenix, AZ 85001',
                'desired_price': '250000',
                'reason_for_selling': 'Testing the system - urgent sale needed'
            },
            {
                'id': 'TEST_002',
                'firstName': 'Jane',
                'lastName': 'Smith',
                'email': 'jane.smith@example.com',
                'phone': '555-987-6543',
                'property_address': '456 Sample Ave, Tampa, FL 33601',
                'desired_price': '180000',
                'reason_for_selling': 'Inherited property, considering sale'
            }
        ]
        
        # Import the data
        integrator = create_contact_integrator()
        result = integrator.bulk_import_contact_forms(
            sample_data, 
            database_info['database_id'],
            create_properties=True
        )
        
        print(f"✅ Sample data imported successfully!")
        print(f"   - Contacts imported: {result['imported_contacts']}")
        print(f"   - Properties imported: {result['imported_properties']}")
        
        if result['errors']:
            print(f"   - Errors: {len(result['errors'])}")
            for error in result['errors'][:2]:
                print(f"     {error}")
        
        return True
        
    except Exception as e:
        print(f"❌ Failed to import sample data: {str(e)}")
        return False

def cleanup_test_database(database_info):
    """Clean up test database"""
    if not database_info:
        return
    
    print(f"\n🧹 Cleaning up test database...")
    
    try:
        client = create_baserow_client()
        success = client.delete_database(database_info['database_id'])
        
        if success:
            print(f"✅ Test database deleted successfully")
        else:
            print(f"⚠️  Failed to delete test database (ID: {database_info['database_id']})")
            
    except Exception as e:
        print(f"❌ Error during cleanup: {str(e)}")

def run_comprehensive_test():
    """Run all tests"""
    print("🚀 Starting Baserow Property Analysis System Tests")
    print("=" * 60)
    
    tests_passed = 0
    total_tests = 4
    database_info = None
    
    # Test 1: API Connectivity
    if test_api_connectivity():
        tests_passed += 1
    
    # Test 2: Resource Listing
    if test_list_resources():
        tests_passed += 1
    
    # Test 3: Database Creation
    database_info = test_create_test_database()
    if database_info:
        tests_passed += 1
        
        # Test 4: Data Import (only if database created)
        if test_sample_data_import(database_info):
            tests_passed += 1
    
    # Cleanup
    if database_info:
        cleanup_test_database(database_info)
    
    # Summary
    print("\n" + "=" * 60)
    print(f"🏁 Test Results: {tests_passed}/{total_tests} tests passed")
    
    if tests_passed == total_tests:
        print("🎉 All tests passed! System is ready for production use.")
        print("\n📖 Next steps:")
        print("   1. Run 'python cli.py create --sample' to create your production database")
        print("   2. Import your existing contact form data")
        print("   3. Start analyzing properties!")
        return True
    else:
        print("⚠️  Some tests failed. Please check the errors above.")
        return False

if __name__ == '__main__':
    success = run_comprehensive_test()
    sys.exit(0 if success else 1)