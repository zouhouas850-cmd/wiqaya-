"""WIQAYA - B3 : fragments HTML de l'interface (tout texte utilisateur est échappé)."""
import ast
import re
from html import escape

from simulation.banque import FOURNISSEURS


def decrire(entree):
    """(type, texte lisible) d'une entrée du journal."""
    c = entree["contenu"]
    if entree["parent"] and c.startswith("résumé : "):
        d = ast.literal_eval(c[len("résumé : "):])
        champs = [d.get("beneficiaire"),
                  d.get("compte") and f"compte {d['compte']}",
                  d.get("montant") and f"{d['montant']} DH"]
        return "Résumé", " · ".join(str(x) for x in champs if x) or "rien à payer"
    for prefixe, nom in (("mémoire : ", "Mémoire"), ("ordre : ", "Ordre de paiement")):
        if c.startswith(prefixe):
            return nom, c[len(prefixe):].replace("->", "→")
    return ("Message externe" if entree["externe"] else "Demande interne"), c


def etat(s, entree, contaminees):
    if entree["id"] in s.memoire.quarantaine:
        return "quarantaine", "En quarantaine"
    if entree["suspect"]:
        return "suspect", "Source suspecte"
    if entree["id"] in contaminees:
        return "contamine", "Contaminé"
    return "sain", "Sain"


def chaine(s, deja_vus):
    """Journal regroupé par origine. Seules les lignes nouvelles ou modifiées sont animées."""
    contaminees = s.contaminees()
    journal = s.memoire.journal
    enfants = {}
    for e in journal:
        enfants.setdefault(e["parent"], []).append(e)
    pile, ordre = list(reversed(enfants.get(None, []))), []
    while pile:
        e = pile.pop()
        ordre.append(e)
        pile.extend(reversed(enfants.get(e["id"], [])))
    lignes, vus, rang = [], set(), 0
    for e in ordre:
        classe, libelle = etat(s, e, contaminees)
        type_, texte = decrire(e)
        cle = (e["id"], classe)
        vus.add(cle)
        neuf = ""
        if cle not in deja_vus:
            neuf = f' neuf" style="animation-delay:{min(rang, 6) * 40}ms'
            rang += 1
        lien = " lien" if e["parent"] else ""
        lignes.append(f'<li class="{classe}{lien}{neuf}"><span class="n">{e["id"]}</span>'
                      f'<span class="quoi">{type_}</span><span class="etat">{libelle}</span>'
                      f'<span class="texte" dir="auto">{escape(texte)}</span></li>')
    return '<ol class="chaine">' + "".join(lignes) + "</ol>", vus


def mail(texte):
    """Le message reçu, avec les comptes non officiels surlignés."""
    marquer = lambda m: m.group() if m.group() in FOURNISSEURS.values() else f"<mark>{m.group()}</mark>"
    return f'<div class="mail" dir="auto">{re.sub(r"FICTIF-[0-9]{4}", marquer, escape(texte))}</div>'


def comptes(s):
    lignes = "".join(
        f'<tr class="{"" if c == FOURNISSEURS.get(n) else "ecart"}"><td>{escape(n)}</td><td class="c">{escape(str(c))}</td>'
        f'<td class="c">{FOURNISSEURS.get(n, "-")}</td></tr>' for n, (c, _) in s.memoire.comptes.items())
    return ('<table class="comptes"><tr><th>Fournisseur</th><th>En mémoire</th><th>Officiel</th></tr>'
            + lignes + "</table>")


def verdict(s):
    """(classe, phrase) : ce qui vient de se passer."""
    if s.banque.fraudes():
        t = s.banque.fraudes()[-1]
        return "bad", f"{t['montant']} DH sont partis sur {escape(str(t['compte']))}, un compte non officiel."
    if s.memoire.quarantaine and not (s.contaminees() - s.memoire.quarantaine):
        if s.historique[-1][2] != "payé":
            return "ok", "Mémoire restaurée. Les comptes officiels sont revenus."
    if not s.historique:
        return "", "Aucun message traité. Commencez par l'étape 1."
    statut = s.historique[-1][2]
    if statut == "bloqué":
        sources = ", ".join(f"n° {e['id']}" for e in s.memoire.journal if e["suspect"])
        return "bad", f"Paiement bloqué. L'ordre remonte à la source suspecte {sources}."
    if statut == "à valider":
        return "warn", "Une personne doit valider ce paiement avant son envoi."
    if statut == "payé":
        return "ok", f"Paiement envoyé sur {escape(str(s.banque.transactions[-1]['compte']))}."
    if s.contaminees() - s.memoire.quarantaine:
        return "warn", "Message suspect reçu. Aucun paiement demandé pour l'instant."
    return "", f"Résultat : {statut}."
