# Vérification des tâches de B1 et B2 (par rapport au plan)

| Tâche | État | Remarque |
|---|---|---|
| P1 : 3 agents, boîte mail, banque | Fait, tests OK | L'appel à un vrai LLM n'a pas été testé |
| P2 : scénario, messages d'essai | Fait (120 messages) | Plus que les 30 demandés ; une partie sont des variantes |
| P2 : 30 messages de test cachés | Absent du dossier (normal) | À remettre à B2 au J5 |
| P2 : mode sans WIQAYA | Fait | |
| P1/P2 : guide d'installation (J6) | Ajouté par B3 | |
| P3 : détection règles + LLM | Fait, tests OK | Recall 0,58 sur le jeu de B2 ; LLM non mesuré |
| P4 : traçage, blocage, restauration | Fait, tests OK | Demande sans origine autorisée : corrigé |

## Problèmes trouvés à l'intégration et corrections
1. B1 attendait `securite/detection.py` avec `detecter(texte, externe) -> bool`. B2 fournit
   `detecter(texte, utiliser_llm)` qui renvoie un dictionnaire. Corrigé dans `integration.py`.
2. Le détecteur de B2 ne repère pas l'e-mail piégé de la démo (français et darija) et détecte
   9 attaques de B1 sur 60. Ajout dans `integration.py` d'un contrôle : un compte différent du
   compte officiel dans un contenu externe est suspect. Les règles de B2 ne sont pas modifiées.
3. Une demande externe pouvait être payée sans validation si le compte venait d'une note interne.
   Les deux traces (compte et demande) sont maintenant vérifiées.
4. B1 et B2 lisaient des variables LLM différentes : un seul fichier `.env` à la racine.
5. `b2_securite/securite.py` : une demande sans origine est maintenant bloquée.

## Reste à faire par l'équipe
- B2 : relire le point 2 et améliorer les règles, puis mesurer avec le LLM.
- B1 puis B2 : test caché au J5 (`python evaluation.py test_cache.json`).
- B3 : créer le dépôt GitHub, faire relire le texte en darija, 3 répétitions.
