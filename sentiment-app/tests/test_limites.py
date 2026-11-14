import pytest
from fastapi.testclient import TestClient
from api.main import app

@pytest.mark.parametrize('payload,code',[
    ({'text':''},422),({'text':'   '},422),({'text':'x'},200),
    ({'text':'x'*2000},200),({'text':'x'*2001},422),({},422),({'text':42},422)
])
def test_limites(payload,code):
    with TestClient(app) as client:
        r=client.post('/predict',json=payload)
    assert r.status_code==code
    if code==422:assert isinstance(r.json()['detail'],list)

def test_non_json():
    with TestClient(app) as client:
        r=client.post('/predict',content='pas du json',headers={'content-type':'application/json'})
    assert r.status_code==422

try:
    from hypothesis import given,strategies as st
except ImportError:
    pass
else:
    @given(st.text(min_size=1,max_size=2000).filter(lambda s:bool(s.strip())))
    def test_textes_non_blancs(texte):
        with TestClient(app) as client:
            r=client.post('/predict',json={'text':texte})
        assert r.status_code==200
        assert r.json()['label'] in ['POSITIVE','NEGATIVE','INDETERMINE']
        assert 0<=r.json()['score']<=1

    @given(st.text(alphabet=' \t\n\r\x85',min_size=1,max_size=100))
    def test_blancs_refuses(texte):
        with TestClient(app) as client:
            r=client.post('/predict',json={'text':texte})
        assert r.status_code==422
