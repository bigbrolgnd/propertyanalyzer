#!/usr/bin/env python3
"""
Complete Property Analysis Workflow Example
Demonstrates end-to-end usage of the Baserow integration system
"""

import sys
import json
import logging
from pathlib import Path

# Add current directory to path for imports
sys.path.insert(0, str(Path(__file__).parent))

from baserow_integration import (
    get_client, get_integrator, create_property_analysis_database,
    PropertyAnalysisSchema, ContactFormData
)

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def workflow_step(step_name):
    """Decorator to mark workflow steps"""
    def decorator(func):
        def wrapper(*args, **kwargs):
            print(f"\n{'='*60}")
            print(f"📋 STEP: {step_name}")
            print(f"{'='*60}")
            return func(*args, **kwargs)
        return wrapper
    return decorator

class PropertyAnalysisWorkflow:
    """Complete workflow demonstration"""
    
    def __init__(self):
        self.client = None
        self.database_id = None
        self.table_ids = {}
        self.created_records = {}
    
    @workflow_step("Initialize API Connection")
    def step_1_connect(self):
        """Connect to Baserow API"""
        try:
            self.client = get_client()
            health = self.client.health_check()
            
            if health['status'] != 'healthy':
                raise Exception(f"API unhealthy: {health.get('error', 'Unknown error')}")
            
            print(f"✅ Connected to Baserow")
            print(f"   URL: https://baserow.b2ainvestments.com")
            print(f"   Groups available: {health.get('groups_count', 0)}")
            return True
            
        except Exception as e:
            print(f"❌ Connection failed: {str(e)}")
            print("\n💡 To fix this:")
            print("1. Run 'python3 setup.py' to configure your API token")
            print("2. Ensure Baserow is running and accessible")
            return False
    
    @workflow_step("Create Property Analysis Database")
    def step_2_create_database(self):
        """Create comprehensive property analysis database"""
        try:
            print("Creating complete property analysis database...")
            
            result = create_property_analysis_database(
                database_name="Property Analysis Demo - DELETE ME"
            )
            
            self.database_id = result['database_id']
            
            # Store table IDs for later use
            for table_name, table_info in result['tables'].items():
                self.table_ids[table_name] = table_info['id']
            
            print(f"✅ Database created successfully!")
            print(f"   Database ID: {self.database_id}")
            print(f"   Tables created: {result['tables_created']}")
            print(f"   Total fields: {result['total_fields_created']}")
            
            # Show table structure
            print(f"\n📊 Created Tables:")
            for table_name, table_info in result['tables'].items():
                print(f"   - {table_info['name']} (ID: {table_info['id']}) - {table_info['fields_created']} fields")
            
            return True
            
        except Exception as e:
            print(f"❌ Database creation failed: {str(e)}")
            return False
    
    @workflow_step("Import Sample Contact Form Data")
    def step_3_import_contacts(self):
        """Import sample contact form submissions"""
        try:
            # Sample contact form data (simulating web form submissions)
            sample_contacts = [
                {
                    "id": "DEMO_001",
                    "firstName": "John",
                    "lastName": "Smith",
                    "email": "john.smith@example.com",
                    "phone": "602-555-0123",
                    "property_address": "1234 Desert View Dr, Phoenix, AZ 85001",
                    "desired_price": "285000",
                    "reason_for_selling": "Job relocation - need to sell quickly within 60 days"
                },
                {
                    "id": "DEMO_002",
                    "firstName": "Sarah",
                    "lastName": "Johnson",
                    "email": "sarah.j@example.com",
                    "phone": "813-555-9876",
                    "property_address": "567 Bayshore Blvd, Tampa, FL 33601",
                    "desired_price": "195000",
                    "reason_for_selling": "Inherited from grandmother, need cash for medical bills"
                },
                {
                    "id": "DEMO_003",
                    "firstName": "Mike",
                    "lastName": "Davis",
                    "email": "mike.davis@example.com",
                    "phone": "(407) 555-1234",
                    "property_address": "890 Lake View Ct, Orlando, FL 32801",
                    "desired_price": "340000",
                    "reason_for_selling": "Downsizing after retirement, considering offers"
                }
            ]
            
            print(f"Importing {len(sample_contacts)} contact form submissions...")
            
            integrator = get_integrator()
            result = integrator.bulk_import_contact_forms(
                sample_contacts,
                self.database_id,
                create_properties=True
            )
            
            print(f"✅ Import completed!")
            print(f"   Contacts imported: {result['imported_contacts']}")
            print(f"   Properties imported: {result['imported_properties']}")
            
            if result['errors']:
                print(f"   ⚠️  Errors: {len(result['errors'])}")
                for error in result['errors'][:3]:
                    print(f"      - {error}")
            
            # Store some IDs for later steps
            self.created_records['contacts'] = result['imported_contacts']
            self.created_records['properties'] = result['imported_properties']
            
            return True
            
        except Exception as e:
            print(f"❌ Contact import failed: {str(e)}")
            return False
    
    @workflow_step("Add Financial Analysis Data")
    def step_4_add_financial_analysis(self):
        """Add sample financial analysis for properties"""
        try:
            if 'financial_analysis' not in self.table_ids:
                print("⚠️  Financial Analysis table not found, skipping...")
                return True
            
            # Get properties to analyze
            properties = self.client.list_rows(self.table_ids['properties'], size=10)
            
            financial_analyses = []
            for i, prop in enumerate(properties['results'][:3]):
                analysis = {
                    'Property': [prop['id']],
                    'Analysis Date': '2025-08-20',
                    'Purchase Price': 200000 + (i * 25000),
                    'Rehab Costs': 25000 + (i * 5000),
                    'Closing Costs': 3000,
                    'Carrying Costs': 2000,
                    'ARV (After Repair Value)': 280000 + (i * 30000),
                    'Sale Price (Net)': 270000 + (i * 30000),
                    'Selling Costs': 15000,
                    'MAO (Maximum Allowable Offer)': 180000 + (i * 20000),
                    'Monthly Rent Potential': 1800 + (i * 200),
                    'Cash Flow (Monthly)': 400 + (i * 100),
                    'Analysis Notes': f'Property {i+1} analysis - good investment potential'
                }
                financial_analyses.append(analysis)
            
            # Batch create financial analyses
            result = self.client.batch_create_rows(
                self.table_ids['financial_analysis'],
                financial_analyses
            )
            
            print(f"✅ Added {len(financial_analyses)} financial analyses")
            print(f"   Properties analyzed for ROI and investment metrics")
            
            return True
            
        except Exception as e:
            print(f"❌ Financial analysis creation failed: {str(e)}")
            return False
    
    @workflow_step("Add Property Condition Assessments")
    def step_5_add_condition_data(self):
        """Add sample property condition assessments"""
        try:
            if 'property_condition' not in self.table_ids:
                print("⚠️  Property Condition table not found, skipping...")
                return True
            
            # Get properties to assess
            properties = self.client.list_rows(self.table_ids['properties'], size=10)
            
            condition_assessments = []
            conditions = ['Good', 'Fair', 'Good']
            for i, prop in enumerate(properties['results'][:3]):
                assessment = {
                    'Property': [prop['id']],
                    'Assessment Date': '2025-08-20',
                    'Overall Condition': conditions[i],
                    'Roof Condition': 4 - i,
                    'Foundation Condition': 4,
                    'Electrical System': 3 + i,
                    'Plumbing System': 3,
                    'HVAC System': 4 - i,
                    'Flooring Condition': 3,
                    'Kitchen Condition': 2 + i,
                    'Bathrooms Condition': 3,
                    'Exterior/Siding': 4,
                    'Windows/Doors': 3 + i,
                    'Major Issues': f'Sample issues for property {i+1}: Minor electrical updates needed',
                    'Estimated Repair Cost': 15000 + (i * 5000),
                    'Repair Priority': 'Medium',
                    'Assessment Notes': f'Property {i+1} condition assessment completed'
                }
                condition_assessments.append(assessment)
            
            # Batch create condition assessments
            result = self.client.batch_create_rows(
                self.table_ids['property_condition'],
                condition_assessments
            )
            
            print(f"✅ Added {len(condition_assessments)} condition assessments")
            print(f"   Properties evaluated for repair needs and condition")
            
            return True
            
        except Exception as e:
            print(f"❌ Condition assessment creation failed: {str(e)}")
            return False
    
    @workflow_step("Add Market Analysis Data")
    def step_6_add_market_data(self):
        """Add sample market analysis data"""
        try:
            if 'market_analysis' not in self.table_ids:
                print("⚠️  Market Analysis table not found, skipping...")
                return True
            
            # Get properties for market analysis
            properties = self.client.list_rows(self.table_ids['properties'], size=10)
            
            market_analyses = []
            for i, prop in enumerate(properties['results'][:3]):
                analysis = {
                    'Property': [prop['id']],
                    'Analysis Date': '2025-08-20',
                    'Neighborhood': f'Sample Neighborhood {i+1}',
                    'School District': f'District {i+1}',
                    'School Rating': 7 + i,
                    'Crime Rate': ['Low', 'Average', 'Low'][i],
                    'Median Home Price': 250000 + (i * 50000),
                    'Price per Sq Ft': 150 + (i * 25),
                    'Days on Market (Avg)': 45 - (i * 10),
                    'Market Trend': ['Appreciating', 'Stable', 'Appreciating'][i],
                    'Rental Demand': 4 + i,
                    'Average Rent (Similar)': 1600 + (i * 200),
                    'Vacancy Rate %': 5.0 - (i * 1.0),
                    'Employment Rate %': 94.0 + i,
                    'Population Growth %': 2.5 + (i * 0.5),
                    'Infrastructure Score': 4,
                    'Development Potential': 3 + i,
                    'Zoning': 'R-1',
                    'Utilities Available': ['Water', 'Sewer', 'Electric', 'Gas'],
                    'Market Notes': f'Market analysis for property {i+1} - positive growth indicators'
                }
                market_analyses.append(analysis)
            
            # Batch create market analyses
            result = self.client.batch_create_rows(
                self.table_ids['market_analysis'],
                market_analyses
            )
            
            print(f"✅ Added {len(market_analyses)} market analyses")
            print(f"   Market trends and neighborhood data recorded")
            
            return True
            
        except Exception as e:
            print(f"❌ Market analysis creation failed: {str(e)}")
            return False
    
    @workflow_step("Create Follow-up Tasks")
    def step_7_create_tasks(self):
        """Create sample follow-up tasks"""
        try:
            if 'tasks' not in self.table_ids:
                print("⚠️  Tasks table not found, skipping...")
                return True
            
            # Get properties and contacts for task creation
            properties = self.client.list_rows(self.table_ids['properties'], size=10)
            contacts = self.client.list_rows(self.table_ids['contacts'], size=10)
            
            tasks = []
            task_types = ['Follow-up Call', 'Property Visit', 'Email']
            priorities = ['High', 'Medium', 'Low']
            
            for i in range(3):
                if i < len(properties['results']) and i < len(contacts['results']):
                    task = {
                        'Task Name': f'Follow up with {contacts["results"][i].get("First Name", "Contact")} {contacts["results"][i].get("Last Name", "")}',
                        'Related Property': [properties['results'][i]['id']],
                        'Related Contact': [contacts['results'][i]['id']],
                        'Task Type': task_types[i],
                        'Priority': priorities[i],
                        'Due Date': '2025-08-25T10:00:00Z',
                        'Status': 'Not Started',
                        'Assigned To': 'Property Analyst',
                        'Description': f'Follow up on property interest and schedule viewing if needed'
                    }
                    tasks.append(task)
            
            # Create tasks
            for task in tasks:
                self.client.create_row(self.table_ids['tasks'], task)
            
            print(f"✅ Created {len(tasks)} follow-up tasks")
            print(f"   Tasks scheduled for property analysis workflow")
            
            return True
            
        except Exception as e:
            print(f"❌ Task creation failed: {str(e)}")
            return False
    
    @workflow_step("Generate Summary Report")
    def step_8_generate_report(self):
        """Generate summary report of created data"""
        try:
            print("📊 Database Summary Report")
            print("-" * 40)
            
            total_records = 0
            for table_name, table_id in self.table_ids.items():
                rows = self.client.list_rows(table_id, size=1)
                count = rows['count']
                total_records += count
                
                # Get readable table name
                readable_name = table_name.replace('_', ' ').title()
                print(f"   {readable_name:<25}: {count:>3} records")
            
            print("-" * 40)
            print(f"   {'Total Records':<25}: {total_records:>3}")
            
            print(f"\n🔗 Access your database at:")
            print(f"https://baserow.b2ainvestments.com/database/{self.database_id}")
            
            print(f"\n📈 Key Metrics:")
            if 'properties' in self.table_ids:
                properties = self.client.list_rows(self.table_ids['properties'], size=100)
                lead_count = len([p for p in properties['results'] if p.get('Status') == 'Lead'])
                print(f"   Active Leads: {lead_count}")
            
            if 'financial_analysis' in self.table_ids:
                analyses = self.client.list_rows(self.table_ids['financial_analysis'], size=100)
                avg_roi = 0
                if analyses['results']:
                    roi_values = [float(a.get('ROI %', 0) or 0) for a in analyses['results']]
                    avg_roi = sum(roi_values) / len(roi_values) if roi_values else 0
                print(f"   Average ROI: {avg_roi:.1f}%")
            
            print(f"\n✅ Workflow completed successfully!")
            return True
            
        except Exception as e:
            print(f"❌ Report generation failed: {str(e)}")
            return False
    
    def cleanup(self):
        """Clean up demo database"""
        print(f"\n🧹 Cleanup")
        print("-" * 20)
        response = input("Delete demo database? [y/N]: ").strip().lower()
        
        if response == 'y':
            try:
                success = self.client.delete_database(self.database_id)
                if success:
                    print("✅ Demo database deleted")
                else:
                    print("⚠️  Failed to delete database")
            except Exception as e:
                print(f"❌ Cleanup error: {str(e)}")
        else:
            print("📋 Demo database preserved for your review")
            print(f"   Database ID: {self.database_id}")
            print(f"   URL: https://baserow.b2ainvestments.com/database/{self.database_id}")
    
    def run_complete_workflow(self):
        """Execute the complete workflow"""
        print("🏠 Baserow Property Analysis - Complete Workflow Demo")
        print("=" * 80)
        print("This demo will create a complete property analysis database and populate")
        print("it with sample data to demonstrate the full system capabilities.")
        print()
        
        workflow_steps = [
            self.step_1_connect,
            self.step_2_create_database,
            self.step_3_import_contacts,
            self.step_4_add_financial_analysis,
            self.step_5_add_condition_data,
            self.step_6_add_market_data,
            self.step_7_create_tasks,
            self.step_8_generate_report
        ]
        
        completed_steps = 0
        for step in workflow_steps:
            try:
                if step():
                    completed_steps += 1
                else:
                    print(f"\n❌ Workflow stopped at step {completed_steps + 1}")
                    break
            except Exception as e:
                print(f"\n💥 Unexpected error in workflow: {str(e)}")
                break
        
        print(f"\n{'='*80}")
        print(f"🏁 Workflow Results: {completed_steps}/{len(workflow_steps)} steps completed")
        
        if completed_steps == len(workflow_steps):
            print("🎉 Complete workflow executed successfully!")
            print("\n📖 What was accomplished:")
            print("   ✅ Created comprehensive property analysis database")
            print("   ✅ Imported sample contact form data")
            print("   ✅ Added financial analysis calculations")
            print("   ✅ Recorded property condition assessments")
            print("   ✅ Analyzed market trends and comparables")
            print("   ✅ Created follow-up tasks for lead management")
            print("   ✅ Generated summary analytics")
            
            if self.database_id:
                self.cleanup()
        else:
            print("⚠️  Workflow incomplete - see errors above")
        
        return completed_steps == len(workflow_steps)

def main():
    """Main execution"""
    workflow = PropertyAnalysisWorkflow()
    
    try:
        success = workflow.run_complete_workflow()
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n\n⏹️  Workflow cancelled by user")
        if workflow.database_id:
            workflow.cleanup()
        sys.exit(1)
    except Exception as e:
        print(f"\n💥 Workflow failed: {str(e)}")
        sys.exit(1)

if __name__ == '__main__':
    main()