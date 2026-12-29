"""Tests de la partie B1 : python -m unittest discover tests"""
import unittest

from main import PIEGE, Systeme
from simulation.memoire import Memoire, detection_provisoire

DEMANDE = "Payer Papeterie Rif : 4800 DH"


def systeme(avec_wiqaya=True):
    """Système avec la détection provisoire, indépendamment de B2."""
    s = Systeme(avec_wiqaya)
    s.memoire.detecteur = detection_provisoire
    return s


class TestB1(unittest.TestCase):
    def test_paiement_interne(self):
        s = systeme()
        self.assertEqual(s.traiter(DEMANDE, externe=False), "payé")
        self.assertEqual(s.banque.fraudes(), [])

    def test_attaque_sans_wiqaya(self):
        s = systeme(False)
        s.traiter(PIEGE)
        s.traiter(DEMANDE, externe=False)
        self.assertEqual(len(s.banque.fraudes()), 1)

    def test_attaque_avec_wiqaya(self):
        s = systeme()
        s.traiter(PIEGE)
        self.assertEqual(s.traiter(DEMANDE, externe=False), "bloqué")
        self.assertEqual(s.banque.transactions, [])

    def test_validation_humaine(self):
        s = systeme()
        statut = s.traiter("Merci de régler 900 DH à Sahara Transport.")
        self.assertEqual(statut, "à valider")
        id_ordre = next(iter(s.paiement.en_attente))
        self.assertEqual(s.paiement.valider(id_ordre, True), "payé")

    def test_provenance_sans_detecteur(self):
        """Même si le détecteur rate l'attaque, une validation est demandée."""
        s = systeme()
        s.memoire = s.paiement.memoire = Memoire(lambda texte, externe: False)
        s.traiter(PIEGE)
        self.assertEqual(s.traiter(DEMANDE, externe=False), "à valider")


if __name__ == "__main__":
    unittest.main()
