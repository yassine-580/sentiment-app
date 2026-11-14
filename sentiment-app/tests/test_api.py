import pytest
from fastapi.testclient import TestClient
from api.main import app

@pytest.fixture
def client():
    with TestClient(app) as c:yield c

def test_root(client):assert client.get('/').status_code==200

def test_health(client):assert client.get('/health').json()['status']=='OK'

def test_positive(client):
    r=client.post('/predict',json={'text':'Très satisfait de mon achat'})
    assert r.status_code==200 and r.json()['label']=='POSITIVE'

def test_negative(client):
    r=client.post('/predict',json={'text':'Produit cassé et service injoignable'})
    assert r.status_code==200 and r.json()['label']=='NEGATIVE'

def test_neutral(client):
    r=client.post('/predict',json={'text':'Le colis est arrivé mardi matin'})
    assert r.status_code==200 and r.json()['label']=='INDETERMINE'

def test_short_negative(client):
    r=client.post('/predict',json={'text':'triste'})
    assert r.status_code==200 and r.json()['label']=='NEGATIVE'

def test_short_positive(client):
    r=client.post('/predict',json={'text':'heureux'})
    assert r.status_code==200 and r.json()['label']=='POSITIVE'

@pytest.mark.parametrize('body',[{'text':''},{'text':'   '},{}, {'text':42},{'text':'x'*2001}])
def test_invalid(client,body):
    r=client.post('/predict',json=body)
    assert r.status_code==422 and isinstance(r.json()['detail'],list)
