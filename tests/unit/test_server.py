"""
Tests for Phase 0 server functionality
"""
import pytest
import json

from src.api.server import create_app

@pytest.fixture
def client():
    """Create test client"""
    app = create_app()
    app.config['TESTING'] = True
    return app.test_client()

def test_health_endpoint(client):
    """Test health check endpoint"""
    response = client.get('/health')
    
    assert response.status_code == 200
    
    data = json.loads(response.data)
    assert data['status'] == 'healthy'
    assert data['version'] == '0.1.0'
    assert data['phase'] == '1'
    assert 'components' in data

def test_health_endpoint_components(client):
    """Test health endpoint component status"""
    response = client.get('/health')
    data = json.loads(response.data)
    
    components = data['components']
    assert components['server'] == 'running'
    assert components['config'] == 'loaded'
    assert components['hardware'] == 'detected'