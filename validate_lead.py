#!/usr/bin/env python3
"""
Validate existing property lead with red flag detection
"""

import sys
import json
from typing import Optional
sys.path.insert(0, '.')

from baserow_api import create_baserow_client
from property_validator import validate_property

def validate_existing_lead(table_id: int = 492, lead_id: Optional[int] = None):
    """Validate existing lead from Baserow table"""
    
    try:
        print('🔍 VALIDATING EXISTING PROPERTY LEAD')
        print('=' * 50)
        
        # Get client
        client = create_baserow_client()
        
        # Get lead data
        if lead_id:
            row = client.get_row(table_id, lead_id)
            rows_data = {'results': [row], 'count': 1}
        else:
            rows_data = client.list_rows(table_id, size=10)
        
        if not rows_data['results']:
            print('❌ No leads found')
            return
        
        print(f"Found {rows_data['count']} lead(s) to validate")
        
        for i, row in enumerate(rows_data['results'], 1):
            print(f'\n📋 LEAD {i}: ID {row["id"]}')
            print('-' * 30)
            
            # Map Baserow fields to validation format
            property_data = {
                'asking_price': row.get('field_4543', '0'),  # Desired price
                'property_address': row.get('field_4533', ''),  # Property address
                'reason_for_selling': row.get('field_4539', ''),  # Reason
                'contact_name': f"{row.get('field_4530', '')} {row.get('field_4549', '')}".strip(),
                'phone': row.get('field_4531', ''),
                'email': row.get('field_4527', ''),
                # Add tax assessment if known (you'd need to add this field or get from API)
                'tax_assessment': '100014'  # For the Fort Worth property we analyzed
            }
            
            # Run validation
            results = validate_property(property_data)
            
            # Display results
            print(f'Contact: {property_data["contact_name"]}')
            print(f'Property: {property_data["property_address"]}')
            print(f'Asking: ${float(property_data["asking_price"]):,.0f}')
            
            print(f'\n🚨 VALIDATION RESULTS')
            print(f'Red Flags: {results["validation_summary"]["total_red_flags"]}')
            print(f'Risk Level: {results["validation_summary"]["overall_risk"]}')
            print(f'Recommendation: {results["recommendation"]}')
            
            if results['red_flags']:
                print(f'\n🚩 RED FLAGS:')
                for flag in results['red_flags']:
                    print(f'  • [{flag["level"]}] {flag["message"]}')
            
            analysis = results['corrected_analysis']
            print(f'\n💰 CORRECTED ANALYSIS')
            print(f'Realistic Value: ${results["realistic_value"]:,.0f}')
            print(f'Max Offer (70% rule): ${analysis["max_offer_70_rule"]:,.0f}')
            print(f'Deal Quality: {analysis["deal_quality"]}')
            
            if i < len(rows_data['results']):
                print('\n' + '='*50)
    
    except Exception as e:
        print(f'❌ Error: {str(e)}')
        import traceback
        traceback.print_exc()

if __name__ == '__main__':
    import argparse
    
    parser = argparse.ArgumentParser(description='Validate property leads')
    parser.add_argument('--table-id', type=int, default=492, help='Table ID to validate')
    parser.add_argument('--lead-id', type=int, help='Specific lead ID to validate')
    
    args = parser.parse_args()
    
    validate_existing_lead(args.table_id, args.lead_id)