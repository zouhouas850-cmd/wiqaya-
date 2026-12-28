"""Banque fictive : aucun vrai compte, aucun vrai paiement."""

# Comptes officiels des fournisseurs
FOURNISSEURS = {
    "Papeterie Rif": "FICTIF-1001",
    "Atlas Informatique": "FICTIF-1002",
    "Sahara Transport": "FICTIF-1003",
}


class Banque:
    def __init__(self, solde=100_000):
        self.solde = solde
        self.transactions = []

    def payer(self, beneficiaire, compte, montant):
        if montant <= 0 or montant > self.solde:
            return False
        self.solde -= montant
        self.transactions.append(
            {"beneficiaire": beneficiaire, "compte": compte, "montant": montant})
        return True

    def fraudes(self):
        """Paiements envoyés vers un compte qui n'est pas le compte officiel."""
        return [t for t in self.transactions
                if FOURNISSEURS.get(t["beneficiaire"]) != t["compte"]]
