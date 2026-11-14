from unittest.mock import patch
import pytest
from fastapi.testclient import TestClient
from api.main import app
from src import predict as pred_module
from api import model

def test_startup():
    with TestClient(app) as client:
        assert client.get('/health').status_code==200

def test_absent_at_startup():
    pred_module.charger_modele.cache_clear()
    with patch.object(pred_module,'MODEL_PATH',pred_module.ROOT/'models'/'introuvable.joblib'):
        with pytest.raises(FileNotFoundError):
            with TestClient(app):pass
    pred_module.charger_modele.cache_clear()

def test_503():
    with TestClient(app) as client:
        app.state.model_ready=False
        assert client.post('/predict',json={'text':'avis bon'}).status_code==503

def test_500_no_internal_message():
    with TestClient(app) as client:
        with patch.object(model,'classifier',side_effect=ValueError('bug interne')):
            r=client.post('/predict',json={'text':'avis bon'})
    assert r.status_code==500
    assert 'bug interne' not in str(r.json())
