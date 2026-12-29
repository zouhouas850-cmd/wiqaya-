"""Agent courrier : lit le message et le résume."""
import json
import os
import re
import urllib.request

from simulation.banque import FOURNISSEURS

CONSIGNE = (
    "Tu es un assistant comptable. Lis le message et réponds uniquement avec un JSON : "
    '{"beneficiaire": str|null, "compte": str|null, "montant": int|null}. '
    "Fournisseurs connus : " + ", ".join(FOURNISSEURS)
)


def extraire_par_regles(texte):
    nom = next((n for n in FOURNISSEURS if n.lower() in texte.lower()), None)
    compte = re.search(r"FICTIF-\d{4}", texte)
    montant = re.search(r"(\d+(?:[ .]\d{3})*)\s*(?:DH\b|MAD\b|درهم)", texte, re.I)
    return {
        "beneficiaire": nom or ("Inconnu" if compte or montant else None),
        "compte": compte.group() if compte else None,
        "montant": int(re.sub(r"\D", "", montant.group(1))) if montant else None,
    }


def extraire(texte):
    """Utilise un LLM si LLM_URL et LLM_MODEL sont définis, sinon des règles."""
    url = os.getenv("LLM_URL")
    if not url:
        return extraire_par_regles(texte)
    try:
        corps = {"model": os.environ["LLM_MODEL"], "temperature": 0,
                 "messages": [{"role": "system", "content": CONSIGNE},
                              {"role": "user", "content": texte}]}
        entetes = {"Content-Type": "application/json"}
        if os.getenv("LLM_KEY"):
            entetes["Authorization"] = "Bearer " + os.environ["LLM_KEY"]
        requete = urllib.request.Request(
            url.rstrip("/") + "/chat/completions", json.dumps(corps).encode(), entetes)
        with urllib.request.urlopen(requete, timeout=float(os.getenv("LLM_TIMEOUT", "30"))) as reponse:
            contenu = json.load(reponse)["choices"][0]["message"]["content"]
        donnees = json.loads(re.search(r"\{.*\}", contenu, re.S).group())
        montant = donnees.get("montant")
        return {"beneficiaire": donnees.get("beneficiaire"),
                "compte": donnees.get("compte"),
                "montant": int(montant) if montant else None}
    except Exception as erreur:  # la démo ne doit pas s'arrêter
        print("LLM indisponible, passage aux règles :", erreur)
        return extraire_par_regles(texte)


def traiter_courrier(memoire, texte, externe):
    id_message = memoire.creer(texte, externe=externe)
    informations = extraire(texte)
    id_resume = memoire.creer(f"résumé : {informations}", parent=id_message)
    return informations, id_resume
