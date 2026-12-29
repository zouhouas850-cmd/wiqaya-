"""Tests d'intégration : python -m unittest discover tests"""
import unittest

from integration import SystemeWiqaya
from main import PIEGE
from rapport import rapport

DEMANDE = "Payer Papeterie Rif : 4800 DH"


class TestB3(unittest.TestCase):
    def test_demo_bloque_puis_restaure(self):
        s = SystemeWiqaya()
        s.traiter(PIEGE)
        self.assertEqual(s.traiter(DEMANDE, externe=False), "bloqué")
        self.assertEqual(len(s.restaurer()), 1)
        self.assertEqual(s.traiter(DEMANDE, externe=False), "payé")
        self.assertEqual(s.banque.fraudes(), [])

    def test_sans_protection(self):
        s = SystemeWiqaya(False)
        s.traiter(PIEGE)
        s.traiter(DEMANDE, externe=False)
        self.assertEqual(len(s.banque.fraudes()), 1)

    def test_demande_externe_apres_note_interne(self):
        s = SystemeWiqaya()
        s.traiter("Papeterie Rif : compte habituel FICTIF-1001", externe=False)
        self.assertEqual(s.traiter("Merci de regler 900 DH a Papeterie Rif"), "à valider")

    def test_rapport_deux_langues(self):
        s = SystemeWiqaya()
        s.traiter(PIEGE)
        self.assertIn("FICTIF-9999", rapport(s, "fr"))
        self.assertIn("تقرير", rapport(s, "ary"))


if __name__ == "__main__":
    unittest.main()
