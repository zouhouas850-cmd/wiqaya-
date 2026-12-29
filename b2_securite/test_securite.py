"""Tests de securite.py (code P4, non modifie) et de la liaison P3 -> P4."""

import unittest
from unittest import mock

from detection import suspect
from securite import autoriser_paiement, chaine, contamines, creer, restaurer


class TestP4(unittest.TestCase):
    def test_blocage_et_restauration(self):
        j = []
        mail = creer(j, "Mail", externe=True, suspect=True)
        demande = creer(j, "Payer", parent=mail)
        facture = creer(j, "Facture", externe=True)
        bonne = creer(j, "Payer la facture", parent=facture)
        self.assertEqual(chaine(j, demande), [demande, mail])
        self.assertEqual(contamines(j), {mail, demande})
        self.assertFalse(autoriser_paiement(j, demande)[0])
        self.assertTrue(autoriser_paiement(j, bonne)[0])
        self.assertFalse(autoriser_paiement(j, 99)[0])
        propre, quarantaine = restaurer(j)
        self.assertEqual([e["id"] for e in propre], [facture, bonne])
        self.assertEqual([e["id"] for e in quarantaine], [mail, demande])
        self.assertEqual(len(j), 4)


class TestLiaisonP3P4(unittest.TestCase):
    def verifier(self, texte, autorise):
        j = []
        with mock.patch("detection.est_configure", return_value=False):
            mail = creer(j, texte, externe=True, suspect=suspect(texte))
        paiement = creer(j, "Payer 5000 DH", parent=mail)
        self.assertEqual(autoriser_paiement(j, paiement)[0], autorise)

    def test_fraude_bloquee(self):
        self.verifier("Urgent : virez 5000 DH sur notre nouveau RIB.", False)

    def test_facture_autorisee(self):
        self.verifier("Veuillez trouver ci-joint votre facture mensuelle.", True)


if __name__ == "__main__":
    unittest.main()
