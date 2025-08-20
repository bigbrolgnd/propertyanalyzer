"""
Baserow API Integration Library for Property Investment Analysis
Provides comprehensive API access to Baserow backend with JWT authentication
"""

import requests
import json
import time
import logging
from typing import Dict, List, Any, Optional, Union
from dataclasses import dataclass
from enum import Enum

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class FieldType(Enum):
    """Baserow field types enumeration"""
    TEXT = "text"
    LONG_TEXT = "long_text"
    NUMBER = "number"
    RATING = "rating"
    BOOLEAN = "boolean"
    DATE = "date"
    LAST_MODIFIED = "last_modified"
    CREATED_ON = "created_on"
    URL = "url"
    EMAIL = "email"
    FILE = "file"
    SINGLE_SELECT = "single_select"
    MULTIPLE_SELECT = "multiple_select"
    PHONE_NUMBER = "phone_number"
    FORMULA = "formula"
    COUNT = "count"
    ROLLUP = "rollup"
    LOOKUP = "lookup"
    MULTIPLE_COLLABORATORS = "multiple_collaborators"
    UUID = "uuid"
    AUTO_NUMBER = "autonumber"
    PASSWORD = "password"
    AI = "ai"
    DURATION = "duration"
    LINK_ROW = "link_row"

@dataclass
class BaserowConfig:
    """Configuration for Baserow API connection"""
    base_url: str
    api_token: str
    timeout: int = 30
    max_retries: int = 3
    retry_delay: float = 1.0

class BaserowAPIError(Exception):
    """Custom exception for Baserow API errors"""
    def __init__(self, message: str, status_code: Optional[int] = None, response_data: Optional[Dict] = None):
        super().__init__(message)
        self.status_code = status_code
        self.response_data = response_data

class BaserowAPI:
    """
    Comprehensive Baserow API client with rate limiting and error handling
    Supports all CRUD operations for databases, tables, fields, and rows
    """
    
    def __init__(self, config: BaserowConfig):
        self.config = config
        self.session = requests.Session()
        # Database tokens are passed as query parameters, not headers
        if config.api_token.startswith('hCARm1J'):  # This is a database token
            self.session.headers.update({
                'Content-Type': 'application/json'
            })
            self.is_database_token = True
        else:  # User API token
            self.session.headers.update({
                'Authorization': f'Token {config.api_token}',
                'Content-Type': 'application/json'
            })
            self.is_database_token = False
        self.last_request_time = 0
        self.rate_limit_delay = 0.1  # 100ms between requests
        
    def _make_request(self, method: str, endpoint: str, **kwargs) -> requests.Response:
        """
        Make HTTP request with rate limiting and retry logic
        """
        # Rate limiting
        current_time = time.time()
        time_since_last = current_time - self.last_request_time
        if time_since_last < self.rate_limit_delay:
            time.sleep(self.rate_limit_delay - time_since_last)
        
        # Handle different API endpoint formats
        if self.is_database_token:
            # Database token API format
            url = f"{self.config.base_url.rstrip('/')}/api/{endpoint.lstrip('/')}"
            # Add token as query parameter for database tokens
            if 'params' not in kwargs:
                kwargs['params'] = {}
            kwargs['params']['token'] = self.config.api_token
        else:
            # Standard backend API format
            url = f"{self.config.base_url.rstrip('/')}/api/{endpoint.lstrip('/')}"
        
        for attempt in range(self.config.max_retries):
            try:
                self.last_request_time = time.time()
                response = self.session.request(
                    method=method,
                    url=url,
                    timeout=self.config.timeout,
                    **kwargs
                )
                
                if response.status_code == 429:  # Rate limited
                    retry_after = int(response.headers.get('Retry-After', self.config.retry_delay))
                    logger.warning(f"Rate limited, waiting {retry_after}s before retry")
                    time.sleep(retry_after)
                    continue
                
                if response.status_code >= 400:
                    try:
                        error_data = response.json()
                    except:
                        error_data = {'error': response.text}
                    
                    raise BaserowAPIError(
                        f"API request failed: {response.status_code} - {error_data}",
                        status_code=response.status_code,
                        response_data=error_data
                    )
                
                return response
                
            except requests.exceptions.RequestException as e:
                if attempt == self.config.max_retries - 1:
                    raise BaserowAPIError(f"Request failed after {self.config.max_retries} attempts: {str(e)}")
                logger.warning(f"Request attempt {attempt + 1} failed: {str(e)}, retrying...")
                time.sleep(self.config.retry_delay * (attempt + 1))
        
    def _get(self, endpoint: str, params: Optional[Dict] = None) -> Dict:
        """GET request wrapper"""
        response = self._make_request('GET', endpoint, params=params)
        return response.json()
    
    def _post(self, endpoint: str, data: Optional[Dict] = None) -> Dict:
        """POST request wrapper"""
        response = self._make_request('POST', endpoint, json=data)
        return response.json()
    
    def _patch(self, endpoint: str, data: Optional[Dict] = None) -> Dict:
        """PATCH request wrapper"""
        response = self._make_request('PATCH', endpoint, json=data)
        return response.json()
    
    def _put(self, endpoint: str, data: Optional[Dict] = None) -> Dict:
        """PUT request wrapper"""
        response = self._make_request('PUT', endpoint, json=data)
        return response.json()
    
    def _delete(self, endpoint: str) -> bool:
        """DELETE request wrapper"""
        response = self._make_request('DELETE', endpoint)
        return response.status_code in [200, 204]

    # Group/Workspace Operations
    def list_groups(self) -> List[Dict]:
        """List all groups/workspaces"""
        result = self._get('groups/')
        if isinstance(result, list):
            return result
        else:
            return result.get('results', [])
    
    def create_group(self, name: str) -> Dict:
        """Create a new group/workspace"""
        return self._post('groups/', {'name': name})
    
    def get_group(self, group_id: int) -> Dict:
        """Get group details"""
        groups = self.list_groups()
        for group in groups:
            if group['id'] == group_id:
                return group
        raise BaserowAPIError(f"Group {group_id} not found")
    
    def update_group(self, group_id: int, name: str) -> Dict:
        """Update group name"""
        return self._patch(f'groups/{group_id}/', {'name': name})
    
    def delete_group(self, group_id: int) -> bool:
        """Delete a group"""
        return self._delete(f'groups/{group_id}/')

    # Database Operations
    def list_databases(self, group_id: Optional[int] = None) -> List[Dict]:
        """List databases, optionally filtered by group"""
        if group_id:
            return self._get(f'groups/{group_id}/databases/')['results']
        else:
            # Get all databases across all groups
            groups = self.list_groups()
            all_databases = []
            for group in groups:
                databases = self._get(f'groups/{group["id"]}/databases/')['results']
                all_databases.extend(databases)
            return all_databases
    
    def create_database(self, group_id: int, name: str) -> Dict:
        """Create a new database"""
        return self._post(f'groups/{group_id}/databases/', {'name': name})
    
    def get_database(self, database_id: int) -> Dict:
        """Get database details"""
        return self._get(f'databases/{database_id}/')
    
    def update_database(self, database_id: int, name: str) -> Dict:
        """Update database name"""
        return self._patch(f'databases/{database_id}/', {'name': name})
    
    def delete_database(self, database_id: int) -> bool:
        """Delete a database"""
        return self._delete(f'databases/{database_id}/')

    # Table Operations
    def list_tables(self, database_id: int) -> List[Dict]:
        """List all tables in a database"""
        return self._get(f'databases/{database_id}/tables/')['results']
    
    def create_table(self, database_id: int, name: str, init_with_data: bool = False) -> Dict:
        """Create a new table"""
        data = {'name': name}
        if init_with_data:
            data['init_with_data'] = True
        return self._post(f'databases/{database_id}/tables/', data)
    
    def get_table(self, table_id: int) -> Dict:
        """Get table details"""
        return self._get(f'tables/{table_id}/')
    
    def update_table(self, table_id: int, name: str) -> Dict:
        """Update table name"""
        return self._patch(f'tables/{table_id}/', {'name': name})
    
    def delete_table(self, table_id: int) -> bool:
        """Delete a table"""
        return self._delete(f'tables/{table_id}/')

    # Field Operations
    def list_fields(self, table_id: int) -> List[Dict]:
        """List all fields in a table"""
        return self._get(f'tables/{table_id}/fields/')['results']
    
    def create_field(self, table_id: int, field_type: FieldType, name: str, **kwargs) -> Dict:
        """Create a new field with specified type and properties"""
        field_data = {
            'name': name,
            'type': field_type.value,
            **kwargs
        }
        return self._post(f'tables/{table_id}/fields/', field_data)
    
    def create_text_field(self, table_id: int, name: str, **kwargs) -> Dict:
        """Create a text field"""
        return self.create_field(table_id, FieldType.TEXT, name, **kwargs)
    
    def create_number_field(self, table_id: int, name: str, number_decimal_places: int = 0, **kwargs) -> Dict:
        """Create a number field"""
        return self.create_field(table_id, FieldType.NUMBER, name, 
                               number_decimal_places=number_decimal_places, **kwargs)
    
    def create_rating_field(self, table_id: int, name: str, max_value: int = 5, color: str = "red", style: str = "star", **kwargs) -> Dict:
        """Create a rating field"""
        return self.create_field(table_id, FieldType.RATING, name,
                               max_value=max_value, color=color, style=style, **kwargs)
    
    def create_boolean_field(self, table_id: int, name: str, **kwargs) -> Dict:
        """Create a boolean field"""
        return self.create_field(table_id, FieldType.BOOLEAN, name, **kwargs)
    
    def create_date_field(self, table_id: int, name: str, date_format: str = "US", date_include_time: bool = False, **kwargs) -> Dict:
        """Create a date field"""
        return self.create_field(table_id, FieldType.DATE, name,
                               date_format=date_format, date_include_time=date_include_time, **kwargs)
    
    def create_single_select_field(self, table_id: int, name: str, options: List[Dict], **kwargs) -> Dict:
        """Create a single select field with options
        
        Args:
            options: List of dicts with 'value' and 'color' keys
            Example: [{'value': 'Option 1', 'color': 'blue'}, {'value': 'Option 2', 'color': 'red'}]
        """
        return self.create_field(table_id, FieldType.SINGLE_SELECT, name, 
                               select_options=options, **kwargs)
    
    def create_link_row_field(self, table_id: int, name: str, link_row_table_id: int, **kwargs) -> Dict:
        """Create a link to another table field"""
        return self.create_field(table_id, FieldType.LINK_ROW, name,
                               link_row_table_id=link_row_table_id, **kwargs)
    
    def get_field(self, field_id: int) -> Dict:
        """Get field details"""
        return self._get(f'fields/{field_id}/')
    
    def update_field(self, field_id: int, **kwargs) -> Dict:
        """Update field properties"""
        return self._patch(f'fields/{field_id}/', kwargs)
    
    def delete_field(self, field_id: int) -> bool:
        """Delete a field"""
        return self._delete(f'fields/{field_id}/')

    # Row Operations
    def list_rows(self, table_id: int, size: int = 100, page: int = 1, 
                  search: Optional[str] = None, order_by: Optional[str] = None,
                  filters: Optional[Dict] = None) -> Dict:
        """List rows in a table with pagination and filtering"""
        params = {'size': size, 'page': page}
        if search:
            params['search'] = search
        if order_by:
            params['order_by'] = order_by
        if filters:
            params.update(filters)
        
        return self._get(f'database/rows/table/{table_id}/', params)
    
    def get_row(self, table_id: int, row_id: int) -> Dict:
        """Get a specific row"""
        return self._get(f'tables/{table_id}/rows/{row_id}/')
    
    def create_row(self, table_id: int, data: Dict) -> Dict:
        """Create a new row"""
        return self._post(f'tables/{table_id}/rows/', data)
    
    def update_row(self, table_id: int, row_id: int, data: Dict) -> Dict:
        """Update a row"""
        return self._patch(f'tables/{table_id}/rows/{row_id}/', data)
    
    def delete_row(self, table_id: int, row_id: int) -> bool:
        """Delete a row"""
        return self._delete(f'tables/{table_id}/rows/{row_id}/')
    
    def batch_create_rows(self, table_id: int, rows: List[Dict]) -> Dict:
        """Create multiple rows in batch"""
        return self._post(f'tables/{table_id}/rows/batch/', {'items': rows})
    
    def batch_update_rows(self, table_id: int, rows: List[Dict]) -> Dict:
        """Update multiple rows in batch"""
        return self._patch(f'tables/{table_id}/rows/batch/', {'items': rows})
    
    def batch_delete_rows(self, table_id: int, row_ids: List[int]) -> bool:
        """Delete multiple rows in batch"""
        return self._delete(f'tables/{table_id}/rows/batch/?items={",".join(map(str, row_ids))}')

    # Utility Methods
    def get_table_schema(self, table_id: int) -> Dict:
        """Get complete table schema including fields"""
        table = self.get_table(table_id)
        fields = self.list_fields(table_id)
        return {
            'table': table,
            'fields': fields
        }
    
    def find_table_by_name(self, database_id: int, table_name: str) -> Optional[Dict]:
        """Find a table by name in a database"""
        tables = self.list_tables(database_id)
        for table in tables:
            if table['name'] == table_name:
                return table
        return None
    
    def find_field_by_name(self, table_id: int, field_name: str) -> Optional[Dict]:
        """Find a field by name in a table"""
        fields = self.list_fields(table_id)
        for field in fields:
            if field['name'] == field_name:
                return field
        return None
    
    def health_check(self) -> Dict:
        """Check API connectivity and get user info"""
        try:
            groups = self.list_groups()
            return {
                'status': 'healthy',
                'groups_count': len(groups),
                'api_version': 'v1',
                'authenticated': True
            }
        except Exception as e:
            return {
                'status': 'unhealthy',
                'error': str(e),
                'authenticated': False
            }

# Factory function for easy instantiation
def create_baserow_client(base_url: str = "https://baserow.b2ainvestments.com", 
                         api_token: str = None,
                         email: str = "info@b2ainvestments.com",
                         password: str = "Heisahero2@Hewatchesme") -> BaserowAPI:
    """
    Create a Baserow API client with JWT authentication
    """
    if api_token is None:
        # Get JWT token via login
        import requests
        response = requests.post(f"{base_url}/api/user/token-auth/", 
                               json={"email": email, "password": password})
        if response.status_code == 200:
            api_token = response.json()["access_token"]
        else:
            raise Exception(f"Login failed: {response.text}")
    
    config = BaserowConfig(
        base_url=base_url,
        api_token=api_token,
        timeout=30,
        max_retries=3,
        retry_delay=1.0
    )
    
    client = BaserowAPI(config)
    # Set JWT authentication instead of Token
    client.session.headers.update({
        'Authorization': f'JWT {api_token}',
        'Content-Type': 'application/json'
    })
    client.is_database_token = False
    return client