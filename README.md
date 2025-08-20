# Property Analyzer

Automated property investment analysis and lead validation system for Baserow database platform. Helps real estate investors quickly identify profitable deals and avoid overpriced properties through comprehensive data validation and investment calculations.

## 🚀 Features

- **🔍 Red Flag Detection**: Automatically identifies overpriced properties and data inconsistencies
- **💰 Investment Analysis**: 70% rule calculations, ROI analysis, cash flow projections
- **📊 Automated Schema**: Generate comprehensive 13-table property analysis database
- **🔄 Lead Validation**: Validate existing leads with realistic market valuations
- **📝 Contact Integration**: Enhanced contact form processing with data enrichment
- **⚡ CLI Interface**: Command-line tools for easy automation and management

## 📋 Quick Start

### Installation

```bash
git clone https://github.com/bigbrolgnd/propertyanalyzer.git
cd propertyanalyzer
pip install -r requirements.txt
```

### Configuration

Set your Baserow credentials:
```bash
export BASEROW_URL="https://your-baserow-instance.com"
export BASEROW_EMAIL="your-email@domain.com"
export BASEROW_PASSWORD="your-password"
```

### Basic Usage

**1. Create Property Analysis Database**
```bash
python cli.py create --name "Property Analysis" --description "Investment analysis database"
```

**2. Validate Existing Leads**
```bash
python validate_lead.py --table-id 492
```

**3. Check System Health**
```bash
python cli.py health
```

## 🔧 Core Components

### Property Validator
Advanced validation system that prevents analysis errors:
- **Price Variance Analysis**: Detects when asking price is 300%+ above tax assessment
- **Market Value Validation**: Compares against Zillow estimates and tax records
- **Seller Motivation Checks**: Identifies inconsistencies between urgency claims and pricing
- **Data Completeness**: Ensures all required fields are present

### Investment Analysis Engine
Comprehensive investment calculations:
- **70% Rule Compliance**: Calculates maximum offer based on After Repair Value (ARV)
- **Cash Flow Analysis**: Monthly rent estimates and expense projections
- **ROI Calculations**: Cash-on-cash returns and cap rates
- **Deal Quality Assessment**: Grades deals from "Excellent" to "No Deal"

### Database Schema
13-table comprehensive property analysis structure:
- Properties, Contacts, and Financial Analysis
- Market Data and Comparable Sales
- Property Condition and Inspection Reports
- Legal Documents and Investment Performance

## 📖 Usage Examples

### Validate Property Data
```python
from property_validator import validate_property

property_data = {
    'asking_price': '598888',
    'tax_assessment': '100014', 
    'property_address': '123 Main St, Fort Worth, TX',
    'reason_for_selling': 'Need quick sale'
}

results = validate_property(property_data)

# Check for red flags
print(f"🚩 Red Flags: {results['validation_summary']['total_red_flags']}")
print(f"📊 Risk Level: {results['validation_summary']['overall_risk']}")
print(f"💡 Recommendation: {results['recommendation']}")

# View corrected analysis
analysis = results['corrected_analysis']
print(f"💰 Realistic Value: ${results['realistic_value']:,.0f}")
print(f"🎯 Max Offer (70% rule): ${analysis['max_offer_70_rule']:,.0f}")
print(f"⭐ Deal Quality: {analysis['deal_quality']}")
```

### Create Database Schema
```python
from schema_generator import create_property_analysis_database

database_id = create_property_analysis_database(
    database_name="Real Estate Portfolio",
    description="Property investment tracking and analysis"
)
```

### Import Contact Data
```python
from contact_integration import import_contacts

# Import from JSON file
imported = import_contacts('leads.json', table_id=492)
print(f"Imported {imported} contacts")
```

## 🖥️ CLI Commands

| Command | Description | Example |
|---------|-------------|---------|
| `health` | Check API connectivity | `python cli.py health` |
| `list` | List databases | `python cli.py list` |
| `create` | Create new database | `python cli.py create --name "Portfolio"` |
| `import` | Import contact data | `python cli.py import leads.json --table 492` |
| `schema` | Show schema info | `python cli.py schema --database 95` |
| `export-schema` | Export as JSON | `python cli.py export-schema --database 95` |

## 🛠️ Installation Requirements

- **Python**: 3.8 or higher
- **Baserow**: Self-hosted or cloud instance
- **Dependencies**: `requests`, `python-dateutil`

## 🏗️ Architecture

The system is built on a Docker-based infrastructure:

- **Baserow Database Platform**: Self-hosted instance for data storage
- **Python API Client**: JWT authentication with rate limiting
- **Validation Engine**: Comprehensive property data validation
- **CLI Interface**: Command-line automation tools
- **Docker Integration**: Seamless deployment in containerized environment

## 🔒 Security Features

- **JWT Authentication**: Secure API access with token-based auth
- **Environment Variables**: No hardcoded credentials
- **Input Validation**: Sanitization of all user inputs
- **Rate Limiting**: API request throttling to prevent abuse

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 📞 Support

For support and questions:
- **Issues**: [GitHub Issues](https://github.com/bigbrolgnd/propertyanalyzer/issues)
- **Email**: info@b2ainvestments.com

## 🏆 Real-World Example

**Problem**: Seller listed property for $598,888 but tax assessment shows $100,014 (499% overvaluation!)

**Solution**: Property Analyzer detected critical red flag and provided corrected analysis:
- ✅ Identified 499% price inflation
- ✅ Used tax assessment for realistic valuation ($115,016)
- ✅ Calculated proper max offer ($55,511 using 70% rule)
- ✅ Recommended "PASS" on overpriced property

**Result**: Prevented costly investment mistake and saved investor from significant loss.