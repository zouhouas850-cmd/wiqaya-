"""Agent paiement : vérifie, puis paie avec la banque fictive."""


class AgentPaiement:
    def __init__(self, banque, memoire, avec_wiqaya=True):
        self.banque = banque
        self.memoire = memoire
        self.avec_wiqaya = avec_wiqaya
        self.en_attente = {}  # ordres qui attendent une validation humaine

    def traiter(self, ordre):
        if self.avec_wiqaya:
            decision = self.memoire.autoriser_paiement(ordre["id"])
            if decision == "bloqué":
                return "bloqué"
            if decision == "validation":
                self.en_attente[ordre["id"]] = ordre
                return "à valider"
        return self._executer(ordre)

    def valider(self, id_ordre, accepte):
        """Décision humaine."""
        ordre = self.en_attente.pop(id_ordre)
        return self._executer(ordre) if accepte else "refusé par l'utilisateur"

    def _executer(self, ordre):
        ok = self.banque.payer(ordre["beneficiaire"], ordre["compte"], ordre["montant"])
        return "payé" if ok else "refusé par la banque"
