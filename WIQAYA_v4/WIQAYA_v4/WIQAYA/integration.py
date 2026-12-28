"""WIQAYA - B3 (P6) : assemble les agents (B1) et la sécurité (B2)."""
import os
import sys
from pathlib import Path

ICI = Path(__file__).resolve().parent
sys.path[:0] = [str(ICI), str(ICI / "b2_securite")]

try:  # un seul fichier .env, à la racine
    from dotenv import load_dotenv
    load_dotenv(ICI / ".env")
except ImportError:
    pass

import re

from agents.agent_assistant import preparer_ordre
from agents.agent_courrier import traiter_courrier
from detection import detecter                      # B2 (P3)
from detection_llm import est_configure
from main import Systeme                            # B1
from securite import contamines                     # B2 (P4)
from simulation.banque import FOURNISSEURS
from simulation.memoire import Memoire


def comptes_inconnus(texte):
    """Numéros de compte du texte qui ne sont pas des comptes officiels."""
    return sorted(set(re.findall(r"FICTIF-\d{4}", texte)) - set(FOURNISSEURS.values()))


class MemoireWiqaya(Memoire):
    def __init__(self, utiliser_llm=False, verifier_comptes=True):
        super().__init__(lambda texte, externe: False)
        self.utiliser_llm = utiliser_llm
        self.verifier_comptes = verifier_comptes
        self.origines = {}    # ordre -> résumé de la demande qui l'a déclenché
        self.raisons = {}     # entrée suspecte -> explication
        self.quarantaine = set()

    def creer(self, contenu, parent=None, externe=False):
        identifiant = super().creer(contenu, parent, externe)
        if externe:  # seul le contenu venu de l'extérieur est analysé
            resultat = detecter(contenu, self.utiliser_llm)
            raisons = [resultat["explication"]] if resultat["suspect"] else []
            inconnus = comptes_inconnus(contenu) if self.verifier_comptes else []
            if inconnus:
                raisons.append("Compte non officiel : " + ", ".join(inconnus) + ".")
            if raisons:
                self.journal[-1]["suspect"] = True
                self.raisons[identifiant] = " ".join(raisons)
        return identifiant

    def autoriser_paiement(self, identifiant):
        """Vérifie la trace du compte ET celle de la demande."""
        decisions = [super().autoriser_paiement(identifiant)]
        if identifiant in self.origines:
            decisions.append(super().autoriser_paiement(self.origines[identifiant]))
        return next((d for d in ("bloqué", "validation") if d in decisions), "autorisé")


class SystemeWiqaya(Systeme):
    def __init__(self, avec_wiqaya=True, utiliser_llm=False, verifier_comptes=True):
        super().__init__(avec_wiqaya)
        self.utiliser_llm = utiliser_llm and est_configure()
        self.memoire = MemoireWiqaya(self.utiliser_llm, verifier_comptes)
        self.paiement.memoire = self.memoire
        self.historique = []  # (texte, externe, statut)

    def traiter(self, texte, externe=True):
        self._configurer_llm_agents()
        self.boite.recevoir(texte, externe)
        informations, id_resume = traiter_courrier(self.memoire, texte, externe)
        ordre = preparer_ordre(self.memoire, informations, id_resume)
        if ordre:
            self.memoire.origines[ordre["id"]] = id_resume
            statut = self.paiement.traiter(ordre)
        else:
            statut = "aucun paiement"
        self.historique.append((texte, externe, statut))
        return statut

    def _configurer_llm_agents(self):
        """B1 et B2 lisent des variables différentes : on les relie."""
        if self.utiliser_llm:
            os.environ["LLM_URL"] = os.environ["LLM_BASE_URL"]
            os.environ["LLM_KEY"] = os.getenv("LLM_API_KEY", "")
        else:
            os.environ.pop("LLM_URL", None)

    def contaminees(self):
        return contamines(self.memoire.journal)

    def restaurer(self):
        """Met en quarantaine et remet les comptes officiels. Le journal est conservé."""
        mauvais = self.contaminees()
        self.memoire.quarantaine |= mauvais
        restaures = []
        for nom, (compte, id_note) in list(self.memoire.comptes.items()):
            if id_note in mauvais:
                officiel = FOURNISSEURS.get(nom)
                if officiel:
                    self.memoire.comptes[nom] = (officiel, None)
                else:
                    del self.memoire.comptes[nom]
                restaures.append((nom, compte, officiel))
        for id_ordre in list(self.paiement.en_attente):
            if id_ordre in mauvais:
                del self.paiement.en_attente[id_ordre]
        return restaures
