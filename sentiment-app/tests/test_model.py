from src.predict import predict
from api.model import classifier

def test_positive():
    p=predict('Excellent rapport qualité prix, très satisfait de mon achat')
    assert p['label']=='POSITIVE' and 0.5<=p['score']<=1

def test_negative():
    assert predict('Produit cassé et service injoignable')['label']=='NEGATIVE'
    assert classifier('Colis abîmé, service client injoignable')['label']=='NEGATIVE'

def test_empty():
    import pytest
    with pytest.raises(ValueError):predict('   ')

def test_neutral_message_is_indeterminate():
    assert classifier('Le colis est arrivé mardi matin')['label']=='INDETERMINE'

def test_short_sentiment_words_are_classified():
    assert classifier('triste')['label']=='NEGATIVE'
    assert classifier('excellent')['label']=='POSITIVE'
    assert classifier('heureux')['label']=='POSITIVE'
