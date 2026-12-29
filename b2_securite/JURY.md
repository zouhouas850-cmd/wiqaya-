# Préparation au jury (P3)

## Schéma
```mermaid
flowchart TD
  M[E-mail] --> N[Normalisation] --> R[Règles]
  M --> L[LLM] --> V{JSON valide ?}
  V -- non --> X[Ignoré et journalisé]
  R --> O{OU}
  V -- oui --> O
  O --> P4[creer suspect=...] --> B[autoriser_paiement] --> Q[restaurer : quarantaine]
```

## Fonctions importantes
| Fonction | Ce qu'elle fait |
|---|---|
| `normaliser` | Copie simplifiée du texte |
| `forme_arabizi` | Convertit les chiffres-lettres, réduit les lettres doubles |
| `signaux` | Cherche les motifs phrase par phrase, ignore les préventions |
| `analyser_regles` | Combine les signaux |
| `valider` | Rejette toute réponse LLM incorrecte |
| `analyser_llm` | Appelle l'API, gère délai et erreurs |
| `detecter` | Applique le OU |
| `creer` (P4) | Ajoute au journal avec `parent` et `suspect` |
| `autoriser_paiement` (P4) | Bloque si la chaîne contient un élément contaminé |
| `restaurer` (P4) | Sépare propre et quarantaine sans effacer la trace |

## Les questions de base
**Pourquoi règles + LLM ?** Les règles sont rapides, explicables et hors ligne. Le LLM peut comprendre
des reformulations. Ce gain reste à mesurer sur notre dataset.

**Pourquoi normaliser ?** « PAYEZ », « payéz » et « paaayez » doivent être reconnus pareil.

**Comment marche l'arabizi ?** 3, 7, 9 remplacent des sons arabes. On convertit ces chiffres dans les
mots mélangés, pas dans les montants.

**Comment éviter les faux positifs ?** Un mot seul ne suffit pas, il faut une intention et une combinaison.
Mesuré : 2 fausses alertes sur 50 messages normaux.

**Comment résister au prompt injection ?** Prompt fixe, message transmis comme donnée JSON, réponse
validée, LLM sans outil ni accès au paiement, et il ne peut pas annuler les règles. Cela réduit le
risque sans le supprimer : un LLM manipulé peut répondre « normal » sur une attaque que les règles ratent.

**Si le LLM tombe en panne ?** Les règles décident, l'erreur est journalisée, l'application continue.

**Pourquoi le LLM n'annule pas les règles ?** Il est manipulable ; un attaquant ne doit pas pouvoir
désactiver une alerte. Prix à payer : une fausse alerte des règles reste.

**Precision, recall, F1 ?** Sur nos règles : precision 29/31 = 0,94 ; recall 29/50 = 0,58 ;
F1 = 58/81 = 0,72. Quand le système alerte il a souvent raison, mais il rate 42 % des attaques.

## Questions difficiles
1. **Un recall de 0,58, est-ce suffisant ?** Non pour un usage réel. C'est la mesure des règles seules
   sur des messages non utilisés pour les écrire. En réel : validation humaine de tout nouveau RIB.
2. **Vos données sont-elles représentatives ?** Non : 100 messages fictifs, 20 par langue, écrits par une
   IA. Les écarts entre langues sont peu significatifs à cette taille.
3. **Pourquoi des expressions régulières plutôt qu'un classifieur entraîné ?** Pas de données réelles,
   six jours, et chaque alerte doit être explicable.
4. **Comment contourner vos règles ?** Reformuler sans les mots prévus, couper les mots, envoyer une image.
5. **Et si le texte « False » est passé à `creer` ?** Il serait considéré comme vrai. `suspect()` renvoie
   toujours un vrai booléen.
6. **P4 a-t-il des failles ?** `autoriser_paiement(journal, None)` autorise, et un paiement créé sans
   `parent` n'est pas relié au mail. À corriger avec le binôme.
7. **Le OU augmente-t-il les fausses alertes ?** Oui, il additionne celles des deux détecteurs. On
   préfère vérifier un paiement légitime que payer un fraudeur.

## Démo en 3 minutes
1. `streamlit run app.py`, analyser l'exemple : suspect, paiement bloqué.
2. « Quarantaine et restauration ».
3. Réinitialiser, coller « Veuillez trouver ci-joint votre facture mensuelle. » : paiement autorisé.
4. Montrer honnêtement le tableau des résultats et les limites.
