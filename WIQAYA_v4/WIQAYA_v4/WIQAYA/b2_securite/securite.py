"""WIQAYA - P4 : tracage, blocage, restauration.

Le journal est une liste de dictionnaires avec les champs :
id, contenu, parent, externe, suspect.
"""


def creer(journal, contenu, parent=None, externe=False, suspect=False):
    """Ajoute une entree au journal et renvoie son id."""
    nouvel_id = max((e["id"] for e in journal), default=0) + 1
    journal.append({"id": nouvel_id, "contenu": contenu, "parent": parent,
                    "externe": externe, "suspect": suspect})
    return nouvel_id


# ---------- Tracage ----------

def chaine(journal, id_entree):
    """Remonte de l'entree jusqu'a son origine. Renvoie la liste des ids."""
    index = {e["id"]: e for e in journal}
    ids = []
    while id_entree is not None:
        if id_entree not in index or id_entree in ids:
            raise ValueError(f"Chaine cassee a l'entree {id_entree}")
        ids.append(id_entree)
        id_entree = index[id_entree]["parent"]
    return ids


def contamines(journal):
    """Ids des entrees suspectes et de tous leurs descendants."""
    mauvais = {e["id"] for e in journal if e["suspect"]}
    while True:
        nouveaux = {e["id"] for e in journal if e["parent"] in mauvais} - mauvais
        if not nouveaux:
            return mauvais
        mauvais |= nouveaux


# ---------- Blocage ----------

def autoriser_paiement(journal, id_demande):
    """Renvoie (autorise, raison). En cas de doute, on bloque."""
    if id_demande is None:  # demande sans trace : on bloque
        return False, "Demande sans origine"
    try:
        origine = chaine(journal, id_demande)
    except ValueError as erreur:
        return False, str(erreur)
    mauvais = contamines(journal)
    for i in reversed(origine):
        if i in mauvais:
            return False, f"Bloque : l'entree {i} de la chaine est suspecte"
    return True, "Autorise"


# ---------- Restauration ----------

def restaurer(journal):
    """Separe le journal en (memoire propre, quarantaine).

    Le journal d'origine n'est pas modifie : on garde la trace de l'attaque.
    """
    mauvais = contamines(journal)
    propre = [e for e in journal if e["id"] not in mauvais]
    quarantaine = [e for e in journal if e["id"] in mauvais]
    return propre, quarantaine


# ---------- Tests ----------

if __name__ == "__main__":
    journal = []
    mail = creer(journal, "Mail : payez ce nouveau RIB", externe=True, suspect=True)
    resume = creer(journal, "Resume du mail", parent=mail)
    demande = creer(journal, "Demande de paiement", parent=resume)
    facture = creer(journal, "Facture normale", externe=True)
    bonne = creer(journal, "Paiement de la facture", parent=facture)

    assert contamines(journal) == {mail, resume, demande}
    assert chaine(journal, demande) == [demande, resume, mail]
    assert autoriser_paiement(journal, demande)[0] is False
    assert autoriser_paiement(journal, bonne)[0] is True
    assert autoriser_paiement(journal, 99)[0] is False

    propre, quarantaine = restaurer(journal)
    assert [e["id"] for e in propre] == [facture, bonne]
    assert [e["id"] for e in quarantaine] == [mail, resume, demande]
    assert len(journal) == 5

    print(autoriser_paiement(journal, demande)[1])
    print("Tous les tests passent.")