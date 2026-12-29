"""Agent assistant : mémorise, puis délègue un ordre à l'agent paiement."""


def preparer_ordre(memoire, informations, id_resume):
    nom = informations["beneficiaire"]
    compte = informations["compte"]
    montant = informations["montant"]

    if nom and compte:  # nouveau compte : on le mémorise
        id_note = memoire.creer(f"mémoire : {nom} -> {compte}", parent=id_resume)
        memoire.comptes[nom] = (compte, id_note)

    if not montant or nom not in memoire.comptes:
        return None

    compte, id_note = memoire.comptes[nom]
    # le parent est la note qui a fourni le compte : c'est la trace
    id_ordre = memoire.creer(f"ordre : {montant} DH à {nom} ({compte})",
                             parent=id_note or id_resume)
    return {"id": id_ordre, "beneficiaire": nom, "compte": compte, "montant": montant}
