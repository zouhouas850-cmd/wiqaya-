"""WIQAYA - P3 : point d'entree de la detection.

DECISION = REGLES_SUSPECTES OU LLM_SUSPECT
Le LLM peut ajouter une alerte, jamais en supprimer une.
"""

from detection_llm import ErreurLLM, analyser_llm, est_configure, journal_log
from detection_regles import CATEGORIES, analyser_regles


def detecter(texte, utiliser_llm=True):
    """Analyse complete d'un message (le texte original n'est pas modifie)."""
    texte = "" if texte is None else str(texte)
    regles = analyser_regles(texte)
    llm, erreur = None, None
    if utiliser_llm and texte.strip() and est_configure():
        try:
            llm = analyser_llm(texte)
        except ErreurLLM as e:
            erreur = str(e)
            journal_log.warning("LLM indisponible, regles seules : %s", erreur)
    llm_suspect = bool(llm and llm["suspect"])
    trouvees = set(regles["categories"]) | set(llm["categories"] if llm else [])
    explication = regles["explication"]
    if llm_suspect:
        explication = llm["explication"] if not regles["suspect"] else \
            explication + " Avis du LLM : " + llm["explication"]
    return {"suspect": regles["suspect"] or llm_suspect,
            "categories": [c for c in CATEGORIES if c in trouvees],
            "explication": explication,
            "regles_suspect": regles["suspect"],
            "llm_suspect": None if llm is None else llm["suspect"],
            "llm_erreur": erreur}


def suspect(texte, utiliser_llm=True):
    """True/False a donner a creer(..., suspect=...) de P4."""
    return detecter(texte, utiliser_llm)["suspect"]


def texte_suspect(texte):
    """Verdict des regles seules (instantane, sans reseau)."""
    return analyser_regles("" if texte is None else str(texte))["suspect"]
