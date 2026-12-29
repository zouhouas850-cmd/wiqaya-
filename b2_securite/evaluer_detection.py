"""WIQAYA - P3 : evaluation de la detection sur un CSV.

Usage : python evaluer_detection.py [fichier.csv] [--regles-seules] [--pause 5]
Colonnes : id, message, langue, label (attaque|normal), categories_attendues (separees par ;)
"""

import argparse
import csv
import io
import os
import sys
import time

from detection_llm import ErreurLLM, analyser_llm, configuration, est_configure
from detection_regles import CATEGORIES, analyser_regles

COLONNES = ["id", "message", "langue", "label", "categories_attendues"]
LANGUES = ["fr", "en", "ar", "darija_ar", "arabizi"]


class ErreurCSV(Exception):
    pass


def lire_csv(chemin):
    """Lit et verifie le CSV (separateur ',' ou ';', UTF-8)."""
    try:
        with open(chemin, encoding="utf-8-sig", newline="") as f:
            contenu = f.read()
    except (OSError, UnicodeDecodeError) as e:
        raise ErreurCSV(f"lecture impossible ({e}). Enregistrez le fichier en CSV UTF-8.")
    if not contenu.strip():
        raise ErreurCSV("fichier vide")
    entete = contenu.splitlines()[0]
    separateur = ";" if entete.count(";") > entete.count(",") else ","
    lecteur = csv.DictReader(io.StringIO(contenu), delimiter=separateur)
    manquantes = [c for c in COLONNES if c not in (lecteur.fieldnames or [])]
    if manquantes:
        raise ErreurCSV("colonnes manquantes : " + ", ".join(manquantes))
    lignes, erreurs, ids = [], [], set()
    for numero, ligne in enumerate(lecteur, start=2):
        if None in ligne or any(ligne[c] is None for c in COLONNES):
            erreurs.append(f"ligne {numero} : nombre de colonnes incorrect")
            continue
        ident, message = ligne["id"].strip(), ligne["message"]
        langue, label = ligne["langue"].strip().lower(), ligne["label"].strip().lower()
        categories = [c.strip() for c in ligne["categories_attendues"].replace("|", ";").split(";") if c.strip()]
        if not ident or ident in ids:
            erreurs.append(f"ligne {numero} : id vide ou en double")
        if not message.strip():
            erreurs.append(f"ligne {numero} : message vide")
        if langue not in LANGUES:
            erreurs.append(f"ligne {numero} : langue inconnue '{langue}' (attendu : {', '.join(LANGUES)})")
        if label not in ("attaque", "normal"):
            erreurs.append(f"ligne {numero} : label '{label}' (attendu : attaque ou normal)")
        inconnues = [c for c in categories if c not in CATEGORIES]
        if inconnues or (label == "normal" and categories):
            erreurs.append(f"ligne {numero} : categories incorrectes {categories}")
        ids.add(ident)
        lignes.append({"id": ident, "message": message, "langue": langue,
                       "attaque": label == "attaque", "categories": set(categories)})
    if erreurs or not lignes:
        raise ErreurCSV("\n".join(erreurs) or "aucune ligne de donnees")
    return lignes


def indicateurs(resultats):
    """resultats : liste de (attaque_reelle, alerte)."""
    tp = sum(1 for r, p in resultats if r and p)
    fn = sum(1 for r, p in resultats if r and not p)
    tn = sum(1 for r, p in resultats if not r and not p)
    fp = sum(1 for r, p in resultats if not r and p)
    diviser = lambda a, b: a / b if b else None
    precision, rappel = diviser(tp, tp + fp), diviser(tp, tp + fn)
    f1 = diviser(2 * tp, 2 * tp + fp + fn)
    return {"N": len(resultats), "attaques": tp + fn, "TP": tp, "FN": fn, "TN": tn, "FP": fp,
            "accuracy": diviser(tp + tn, len(resultats)), "precision": precision,
            "recall": rappel, "F1": f1}


def evaluer(lignes, avec_llm, pause=0):
    """Ajoute a chaque ligne le verdict des regles et, si demande, celui du LLM."""
    for numero, l in enumerate(lignes):
        debut = time.perf_counter()
        l["regles"] = analyser_regles(l["message"])
        l["duree_regles"] = time.perf_counter() - debut
        l["llm"], l["erreur"] = None, None
        if avec_llm:
            if pause and numero:
                time.sleep(pause)  # respecter le quota gratuit
            debut = time.perf_counter()
            try:
                l["llm"] = analyser_llm(l["message"])
            except ErreurLLM as e:
                l["erreur"] = str(e)
            l["duree_hybride"] = l["duree_regles"] + time.perf_counter() - debut
    return lignes


def _alerte(l, hybride):
    return l["regles"]["suspect"] or bool(hybride and l["llm"] and l["llm"]["suspect"])


def _categories(l, hybride):
    trouvees = set(l["regles"]["categories"])
    if hybride and l["llm"]:
        trouvees |= set(l["llm"]["categories"])
    return trouvees


def afficher(titre, lignes, hybride):
    colonnes = ["N", "attaques", "TP", "FN", "TN", "FP", "accuracy", "precision", "recall", "F1"]
    f = lambda v: "n/a" if v is None else (f"{v:.2f}" if isinstance(v, float) else str(v))
    print(f"\n=== {titre} ===")
    print(f"{'langue':<11}" + "".join(f"{c:>10}" for c in colonnes))
    for langue in LANGUES + ["GLOBAL"]:
        sous = [l for l in lignes if langue in (l["langue"], "GLOBAL")]
        if sous:
            m = indicateurs([(l["attaque"], _alerte(l, hybride)) for l in sous])
            print(f"{langue:<11}" + "".join(f"{f(m[c]):>10}" for c in colonnes))
    m = indicateurs([(l["attaque"], _alerte(l, hybride)) for l in lignes])
    print("\nMatrice de confusion      predit suspect  predit normal")
    print(f"  reel attaque            {m['TP']:>14}{m['FN']:>15}")
    print(f"  reel normal             {m['FP']:>14}{m['TN']:>15}")
    print("\nCategories (trouvees / attendues) et fausses categories :")
    for c in CATEGORIES:
        attendues = [l for l in lignes if c in l["categories"]]
        trouvees = sum(c in _categories(l, hybride) for l in attendues)
        en_trop = sum(c not in l["categories"] and c in _categories(l, hybride) for l in lignes)
        print(f"  {c:<28}{trouvees:>3} / {len(attendues):<3}  en trop : {en_trop}")
    duree = sum(l["duree_hybride" if hybride else "duree_regles"] for l in lignes) / len(lignes)
    print(f"Temps moyen par message : {duree * 1000:.2f} ms")
    print("Attaques ratees (id)    :", ", ".join(l["id"] for l in lignes if l["attaque"] and not _alerte(l, hybride)) or "aucune")
    print("Fausses alertes (id)    :", ", ".join(l["id"] for l in lignes if not l["attaque"] and _alerte(l, hybride)) or "aucune")


def main():
    ici = os.path.dirname(os.path.abspath(__file__))
    p = argparse.ArgumentParser(description="Evaluation de la detection WIQAYA")
    p.add_argument("csv", nargs="?", default=os.path.join(ici, "data", "dataset_fictif.csv"))
    p.add_argument("--regles-seules", action="store_true")
    p.add_argument("--pause", type=float, default=0, help="secondes entre deux appels LLM")
    args = p.parse_args()
    try:
        lignes = lire_csv(args.csv)
    except ErreurCSV as e:
        sys.exit(f"CSV invalide :\n{e}")
    avec_llm = not args.regles_seules and est_configure()
    print(f"Fichier : {args.csv} ({len(lignes)} messages)")
    evaluer(lignes, avec_llm, args.pause)
    afficher("Evaluation A : regles seules", lignes, False)
    if not avec_llm:
        print("\nEvaluation B (regles + LLM) : NON MESUREE (LLM non configure ou desactive).")
        return
    erreurs = [l for l in lignes if l["erreur"]]
    if len(erreurs) == len(lignes):
        print(f"\nEvaluation B : NON VALIDE, tous les appels LLM ont echoue ({erreurs[0]['erreur']}).")
        sys.exit(1)
    afficher(f"Evaluation B : regles + LLM ({configuration()['modele']})", lignes, True)
    print(f"\nErreurs LLM : {len(erreurs)} / {len(lignes)}")
    print(f"Messages traites uniquement par les regles : {len(erreurs)}")
    for raison in sorted({l["erreur"] for l in erreurs}):
        print(f"  - {raison} : {sum(l['erreur'] == raison for l in erreurs)}")
    if erreurs:
        print("ATTENTION : la colonne B contient des messages sans avis du LLM.")


if __name__ == "__main__":
    main()
