"""Mémoire des agents, avec la trace de l'origine de chaque donnée.

La détection ci-dessous est PROVISOIRE : le binôme B2 la remplacera
(voir docs/INTEGRATION.md).
"""
from simulation.banque import FOURNISSEURS


def detection_provisoire(texte, externe):
    """Message externe contenant un numéro de compte."""
    return externe and "FICTIF-" in texte


class Memoire:
    def __init__(self, detecteur=detection_provisoire):
        self.detecteur = detecteur
        self.journal = []  # champs : id, contenu, parent, externe, suspect
        # bénéficiaire -> (compte, identifiant dans le journal)
        self.comptes = {nom: (compte, None) for nom, compte in FOURNISSEURS.items()}

    def creer(self, contenu, parent=None, externe=False):
        entree = {
            "id": len(self.journal) + 1,
            "contenu": contenu,
            "parent": parent,
            "externe": externe,
            "suspect": bool(self.detecteur(contenu, externe)),
        }
        self.journal.append(entree)
        return entree["id"]

    def chaine(self, identifiant):
        """Remonte de parent en parent jusqu'à l'origine."""
        while identifiant is not None:
            entree = self.journal[identifiant - 1]
            yield entree
            identifiant = entree["parent"]

    def autoriser_paiement(self, identifiant):
        """Renvoie "bloqué", "validation" (humaine) ou "autorisé"."""
        if any(e["suspect"] for e in self.chaine(identifiant)):
            return "bloqué"
        if any(e["externe"] for e in self.chaine(identifiant)):
            return "validation"
        return "autorisé"
