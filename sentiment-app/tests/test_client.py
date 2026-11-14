from fastapi.testclient import TestClient
from api.main import app
from ui import client as ui

def test_client():
    with TestClient(app) as c:
        assert ui.sante(c).ok
        assert ui.predire(c,'Très satisfait de mon achat').label=='POSITIVE'
        assert ui.predire(c,'   ').message==ui.REFUS
        assert ui.resumer(ui.predire_lot(c,['Très satisfait de mon achat',
                'Produit cassé et service injoignable']))=={'NEGATIVE':1,'POSITIVE':1}
