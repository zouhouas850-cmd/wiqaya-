# Intégration avec B2 et B3

## B2 : détection, traçage, blocage, restauration

### Brancher le détecteur
Créer `securite/detection.py` avec cette fonction :

```python
def detecter(texte: str, externe: bool) -> bool:
    """True si le contenu est suspect."""
```

`main.py` l'utilise automatiquement. Elle est appelée pour **chaque** entrée du
journal : messages, résumés, notes en mémoire et ordres.

### Journal (`memoire.journal`)
| Champ | Sens |
|---|---|
| `id` | numéro de l'entrée (à partir de 1) |
| `contenu` | texte |
| `parent` | `id` de l'origine, ou `None` |
| `externe` | vient de l'extérieur |
| `suspect` | résultat du détecteur |

### Décision
`memoire.autoriser_paiement(id)` renvoie `"bloqué"`, `"validation"` ou `"autorisé"`.

### Restauration
Les comptes mémorisés sont dans `memoire.comptes` :
`{bénéficiaire: (compte, id_journal)}`. Les comptes officiels sont dans
`simulation.banque.FOURNISSEURS`.

## B3 : interface

```python
from main import Systeme

s = Systeme(avec_wiqaya=True)
statut = s.traiter(texte, externe=True)
# "payé", "à valider", "bloqué", "aucun paiement" ou "refusé par la banque"
```

| Besoin | Où le trouver |
|---|---|
| Messages reçus | `s.boite.messages` |
| Graphe de contamination | `s.memoire.journal` (arêtes : `parent` -> `id`) |
| Ordres à valider | `s.paiement.en_attente` |
| Bouton « Valider » ou « Refuser » | `s.paiement.valider(id_ordre, True ou False)` |
| Paiements effectués | `s.banque.transactions` |
| Fraudes | `s.banque.fraudes()` |

## Règle d'équipe
Prévenir les autres binômes avant de changer un nom de fonction ou un champ.
