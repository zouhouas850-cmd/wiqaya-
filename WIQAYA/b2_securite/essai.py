from securite import creer, autoriser_paiement, restaurer

journal = []
mail = creer(journal, "Mail du fournisseur", externe=True, suspect=True)
paiement = creer(journal, "Payer 5000 DH", parent=mail)

print(autoriser_paiement(journal, paiement))
facture = creer(journal, "Facture normale", externe=True)
bonne = creer(journal, "Payer la facture", parent=facture)
print(autoriser_paiement(journal, bonne))
propre, quarantaine = restaurer(journal)
print("Propre :", propre)
print("Quarantaine :", quarantaine)