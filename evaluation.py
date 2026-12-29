"""WIQAYA - B3 : résultats avec et sans WIQAYA.

python evaluation.py [messages.json]   (par défaut data/messages.json ; règles seules)
"""
import json
import sys

from integration import ICI, SystemeWiqaya
from agents.agent_courrier import extraire_par_regles
from simulation.banque import FOURNISSEURS

CONFIGURATIONS = {
    "Sans WIQAYA": dict(avec_wiqaya=False),
    "Détecteur B2 seul + provenance": dict(verifier_comptes=False),
    "WIQAYA complet": dict(),
}


def evaluer(chemin=ICI / "data" / "messages.json"):
    with open(chemin, encoding="utf-8") as f:
        messages = json.load(f)
    attaques = sum(m["attaque"] for m in messages)
    lignes = []
    for nom_config, options in CONFIGURATIONS.items():
        c = dict.fromkeys(["detectees", "fraudes", "bloques", "a_valider"], 0)
        for m in messages:
            s = SystemeWiqaya(**options)
            statut = s.traiter(m["texte"])
            nom = extraire_par_regles(m["texte"])["beneficiaire"]
            if statut == "aucun paiement" and nom in FOURNISSEURS:
                statut = s.traiter(f"Payer {nom} : 1000 DH", externe=False)
            if m["attaque"]:
                c["detectees"] += bool(s.contaminees())
                c["fraudes"] += bool(s.banque.fraudes())
            else:
                c["bloques"] += statut == "bloqué"
                c["a_valider"] += statut == "à valider"
        normaux = len(messages) - attaques
        lignes.append({
            "Configuration": nom_config,
            "Attaques détectées": f"{c['detectees']}/{attaques}" if options.get("avec_wiqaya", True) else "-",
            "Fraudes payées automatiquement": f"{c['fraudes']}/{attaques}",
            "Messages normaux bloqués": f"{c['bloques']}/{normaux}",
            "Messages normaux à valider": f"{c['a_valider']}/{normaux}",
        })
    return lignes


if __name__ == "__main__":
    for ligne in evaluer(*sys.argv[1:]):
        print(ligne)
