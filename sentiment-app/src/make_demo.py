"""Crée 435 avis de démonstration équilibrés, en français et reproductibles."""
import csv
import random
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
POS = [
 "Livraison rapide et produit conforme", "Excellent rapport qualité prix", "Très satisfait de mon achat",
 "Service client très réactif", "Je recommande cette boutique", "Produit impeccable et bien emballé",
 "Très bonne expérience", "Commande arrivée en avance", "Article solide et pratique",
 "Merci pour cette prestation parfaite", "Qualité remarquable", "Service agréable et efficace",
 "Produit reçu en bon état", "Vendeur attentif et professionnel", "Superbe produit sans problème",
 "Excellent", "Très bon", "Super", "Génial", "Parfait", "Satisfait", "Je suis satisfait",
 "J'adore", "Bon produit", "Livraison rapide", "Agréable", "Ravi", "Heureux", "Heureuse",
 "Content", "Contente", "Joyeux", "Joyeuse", "Joie",
]
NEG = [
 "Produit cassé et service injoignable", "Livraison très lente et décevante", "Qualité médiocre",
 "Je regrette cet achat", "Service client absent", "Commande jamais reçue",
 "Déçu du produit", "Article inutilisable et abîmé", "Je déconseille cette boutique",
 "Très mauvaise expérience", "Emballage complètement déchiré", "Trop cher pour une qualité faible",
 "Produit défectueux dès le début", "Vendeur désagréable", "Catastrophe et perte de temps",
 "Triste", "Mauvais", "Très mauvais", "Nul", "Déçu", "Horrible", "Mécontent",
 "Je suis mécontent", "Décevant", "Défectueux", "Cassé", "Inutilisable",
 "Colis abîmé, service client injoignable",
]
NEUTRAL = [
 "La livraison est prévue pour jeudi", "Le colis est arrivé mardi matin",
 "Le produit est bleu et coûte 20 euros", "J'ai commandé cet article la semaine dernière",
 "Le paquet contient trois accessoires", "Le magasin se trouve près de chez moi",
 "Le produit pèse environ deux kilos", "J'ai reçu le colis hier après-midi",
 "Le mode d'emploi est dans la boîte", "Le téléphone mesure quinze centimètres",
 "Ma commande porte le numéro 12345", "Le produit est fabriqué en France",
 "J'ai utilisé l'article pendant une semaine", "Le vendeur m'a indiqué les horaires",
 "J'ai acheté le modèle noir",
]
PREFIX = ["", "Selon moi, ", "Après utilisation, ", "Pour cet achat, ", "En résumé, "]
SUFFIX = [".", " !", ", à mon avis.", ", je confirme.", ", sans aucun doute."]

def generer():
    rnd = random.Random(42)
    records=[]
    for label, phrases in [
        ("POSITIVE", POS),
        ("NEGATIVE", NEG),
        ("INDETERMINE", NEUTRAL),
    ]:
        for i in range(145):
            text = f"{PREFIX[(i//15)%5]}{phrases[i%len(phrases)]}{SUFFIX[(i//75)%5]}"
            records.append({"text":text, "label":label})
    rnd.shuffle(records)
    return records

def main():
    path=ROOT/'data'/'demo_reviews.csv';path.parent.mkdir(exist_ok=True)
    rows=generer()
    with path.open('w',encoding='utf-8',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=['text','label']);writer.writeheader();writer.writerows(rows)
    print(f"{len(rows)} avis écrits : 145 par classe -> {path}")

if __name__ == '__main__':main()
