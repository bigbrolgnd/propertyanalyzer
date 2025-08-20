#!/usr/bin/env python3
"""
Setup Script for Baserow Property Analysis Integration
Handles initial configuration and API token setup
"""

import os
import sys
import json
import getpass
from pathlib import Path

def get_api_token():
    """Get API token from user"""
    print("🔑 Baserow API Token Setup")
    print("=" * 50)
    print("To get your API token:")
    print("1. Go to https://baserow.b2ainvestments.com")
    print("2. Log in to your account")
    print("3. Go to Settings → API tokens")
    print("4. Create a new token with 'Create, read, update and delete' permissions")
    print("5. Copy the token and paste it below")
    print()
    
    while True:
        token = getpass.getpass("Enter your Baserow API token: ").strip()
        if token:
            return token
        print("❌ Token cannot be empty. Please try again.")

def get_base_url():
    """Get base URL with default"""
    default_url = "https://baserow.b2ainvestments.com"
    url = input(f"Baserow URL [{default_url}]: ").strip()
    return url if url else default_url

def test_connection(base_url, api_token):
    """Test API connection"""
    print("\n🔍 Testing connection...")
    
    try:
        # Import here to avoid issues if modules not ready
        sys.path.insert(0, str(Path(__file__).parent))
        from baserow_api import create_baserow_client
        
        client = create_baserow_client(base_url, api_token)
        health = client.health_check()
        
        if health['status'] == 'healthy':
            print("✅ Connection successful!")
            print(f"   Groups available: {health.get('groups_count', 0)}")
            return True
        else:
            print(f"❌ Connection failed: {health.get('error', 'Unknown error')}")
            return False
            
    except Exception as e:
        print(f"❌ Connection test failed: {str(e)}")
        return False

def save_config(base_url, api_token):
    """Save configuration to file"""
    config = {
        'base_url': base_url,
        'api_token': api_token
    }
    
    config_path = Path(__file__).parent / 'config.json'
    
    with open(config_path, 'w') as f:
        json.dump(config, f, indent=2)
    
    print(f"✅ Configuration saved to {config_path}")

def update_api_files(base_url, api_token):
    """Update API configuration in source files"""
    api_file = Path(__file__).parent / 'baserow_api.py'
    
    if api_file.exists():
        # Read current content
        with open(api_file, 'r') as f:
            content = f.read()
        
        # Update default values
        content = content.replace(
            'base_url: str = "https://baserow.b2ainvestments.com"',
            f'base_url: str = "{base_url}"'
        )
        content = content.replace(
            'api_token: str = "hCARm1Jze5V0ufGXycsU1JzHobm6dYg6"',
            f'api_token: str = "{api_token}"'
        )
        
        # Write updated content
        with open(api_file, 'w') as f:
            f.write(content)
        
        print("✅ API configuration updated in source files")

def create_sample_data():
    """Create sample contact form data for testing"""
    sample_data = [
        {
            "id": "SAMPLE_001",
            "firstName": "John",
            "lastName": "Smith",
            "email": "john.smith@example.com",
            "phone": "555-123-4567",
            "property_address": "123 Main St, Phoenix, AZ 85001",
            "desired_price": "250000",
            "reason_for_selling": "Relocating for work, need quick sale"
        },
        {
            "id": "SAMPLE_002",
            "firstName": "Sarah",
            "lastName": "Johnson",
            "email": "sarah.j@example.com",
            "phone": "555-987-6543",
            "property_address": "456 Oak Ave, Tampa, FL 33601",
            "desired_price": "180000",
            "reason_for_selling": "Inherited property, cash needed"
        },
        {
            "id": "SAMPLE_003",
            "firstName": "Mike",
            "lastName": "Davis",
            "email": "mike.davis@example.com",
            "phone": "555-555-0123",
            "property_address": "789 Pine Blvd, Orlando, FL 32801",
            "desired_price": "320000",
            "reason_for_selling": "Downsizing after retirement"
        }
    ]
    
    sample_file = Path(__file__).parent / 'sample_contacts.json'
    
    with open(sample_file, 'w') as f:
        json.dump(sample_data, f, indent=2)
    
    print(f"✅ Sample contact data created: {sample_file}")
    return sample_file

def main():
    """Main setup process"""
    print("🏠 Baserow Property Analysis Integration Setup")
    print("=" * 60)
    print("This script will help you configure the integration with your Baserow instance.")
    print()
    
    # Get configuration
    base_url = get_base_url()
    api_token = get_api_token()
    
    # Test connection
    if not test_connection(base_url, api_token):
        print("\n❌ Setup failed due to connection issues.")
        print("Please check your API token and try again.")
        sys.exit(1)
    
    # Save configuration
    save_config(base_url, api_token)
    update_api_files(base_url, api_token)
    
    # Create sample data
    sample_file = create_sample_data()
    
    print("\n🎉 Setup completed successfully!")
    print("\n📖 Next steps:")
    print("1. Create your first database:")
    print("   python3 cli.py create --sample")
    print()
    print("2. Or import your existing contact data:")
    print("   python3 cli.py import --database-id YOUR_DB_ID --data your_contacts.json")
    print()
    print("3. Test with sample data:")
    print(f"   python3 cli.py import --database-id YOUR_DB_ID --data {sample_file}")
    print()
    print("📋 Useful commands:")
    print("   python3 cli.py health          # Check connection")
    print("   python3 cli.py list            # List existing resources") 
    print("   python3 cli.py schema          # View database schema")
    print()
    print("📖 For more information, see README.md")

if __name__ == '__main__':
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nSetup cancelled by user.")
        sys.exit(1)
    except Exception as e:
        print(f"\n❌ Setup failed: {str(e)}")
        sys.exit(1)