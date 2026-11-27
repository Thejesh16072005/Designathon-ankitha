from fastapi.testclient import TestClient
from src.main import app

client = TestClient(app)


def test_health():
    response = client.get('/health')
    assert response.status_code == 200
    assert response.json()['status'] == 'healthy'


def test_demo_and_plans():
    response = client.post('/api/v1/demo/start')
    assert response.status_code == 200
    result = response.json()['data']
    assert result['status'] == 'approved_pending'
    assert len(result['plans']) >= 3


def test_dashboard_metrics():
    response = client.get('/api/v1/dashboard')
    assert response.status_code == 200
    assert 'metrics' in response.json()['data']


def test_complete_controller_flow():
    login = client.post('/api/v1/auth/login', json={'username': 'controller', 'password': 'controller'})
    assert login.status_code == 200
    token = login.json()['data']['access_token']
    headers = {'Authorization': f'Bearer {token}'}

    demo = client.post('/api/v1/demo/start', headers=headers)
    assert demo.status_code == 200
    payload = demo.json()['data']
    assert len(payload['plans']) >= 3

    plan_id = payload['plans'][0]['id']
    approval = client.post('/api/v1/approvals', headers=headers, json={'plan_id': plan_id, 'decision': 'approve', 'reason': 'Operational review complete'})
    assert approval.status_code == 200

    disruption_id = payload['disruption']['id']
    replan = client.post('/api/v1/replan', headers=headers, json={'disruption_id': disruption_id, 'condition': 'RUNWAY R1 REOPENED'})
    assert replan.status_code == 200

    traveler = client.get('/api/v1/traveler/PAX-0001', headers=headers)
    assert traveler.status_code == 200
