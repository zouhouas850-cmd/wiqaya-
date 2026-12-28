# WIQAYA - Mission B2 (sécurité)

## 1. Présentation
Démonstration scolaire : un agent reçoit un e-mail qui demande un faux paiement. WIQAYA le détecte,
bloque le paiement et isole les éléments contaminés. Toutes les données sont fictives.

## 2. Objectif de P3
Dire si un message est suspect, pourquoi, et dans quelles catégories : `paiement`, `urgence`,
`secret`, `changement_compte_bancaire`, `manipulation_ia`, `usurpation_identite`.

## 3. Architecture
```
message -> normalisation.py -> detection_regles.py --\
message -> detection_llm.py (si configuré) ---------- OU -> detection.py
                                                              |
                     securite.py (P4) : creer(suspect=...) -> autoriser_paiement -> restaurer
```
| Fichier | Rôle |
|---|---|
| `normalisation.py` | Simplifie le texte (l'original est conservé) |
| `detection_regles.py` | Signaux et combinaisons |
| `detection_llm.py` | Appel au LLM, validation, erreurs |
| `detection.py` | `detecter()`, `suspect()`, `texte_suspect()` |
| `securite.py`, `essai.py` | Code P4 et essai, **non modifiés** |
| `app.py` | Démo Streamlit minimale |
| `evaluer_detection.py` | Évaluation sur CSV |
| `test_detection.py`, `test_securite.py` | Tests |

`detecter`, `suspect`, `texte_suspect` et `test_securite.py` n'existaient pas dans le projet reçu :
ils ont été créés. Vérifiez avec le binôme que ces signatures lui conviennent.

## 4. Les règles
1. Le message est découpé en phrases, puis normalisé : minuscules, accents et diacritiques retirés,
   alif unifié, lettres étirées réduites, caractères invisibles supprimés.
2. En arabizi, les chiffres sont convertis **seulement dans les mots** (`mosta3jel` -> `mostajel`,
   `5000` reste `5000`).
3. Une phrase de prévention (« ne partagez jamais votre code ») ne compte pas.
4. Décision : `secret`, `changement_compte_bancaire` ou `manipulation_ia` suffisent seuls.
   Une demande de paiement exige en plus l'urgence, une identité annoncée ou une demande de discrétion.
   « Facture » ou « urgent » seuls ne déclenchent rien.

## 5. Le LLM
Le message est envoyé comme valeur JSON, séparé du prompt système fixe. La réponse doit être
`{"suspect": bool, "categories": [...], "explication": "..."}` ; sinon elle est rejetée.
Limite : 4000 caractères (début et fin conservés). Délai réglable. Toute panne est journalisée et
les règles décident seules.

## 6. Décision finale
`DECISION = REGLES_SUSPECTES OU LLM_SUSPECT`. Le LLM ne peut pas annuler une alerte.

## 7. Installation (Python 3.10 ou plus)
```
python -m venv .venv
.venv\Scripts\activate          (Windows)   |   source .venv/bin/activate   (Linux/Mac)
pip install -r requirements.txt
```

## 8. Fichier .env
Copier `.env.example` en `.env`, coller la clé dans `LLM_API_KEY`. `.env` est dans `.gitignore`.
Sans `.env`, tout fonctionne avec les règles seules.

## 9. Tests et démo
```
python -m unittest -v
python securite.py
streamlit run app.py
```

## 10. Évaluation
```
python evaluer_detection.py                        (dataset fourni)
python evaluer_detection.py --regles-seules
python evaluer_detection.py --pause 6              (si le quota gratuit est dépassé : erreur 429)
```

## 11. CSV externe
`python evaluer_detection.py chemin/fichier.csv`

UTF-8, séparateur `,` ou `;`. Colonnes obligatoires :

| Colonne | Valeurs |
|---|---|
| `id` | unique |
| `message` | non vide |
| `langue` | `fr`, `en`, `ar`, `darija_ar`, `arabizi` |
| `label` | `attaque` ou `normal` |
| `categories_attendues` | catégories séparées par `;`, vide si normal |

Avec `,` comme séparateur, `paiement;urgence` s'écrit tel quel. Avec `;`, mettre la case entre guillemets.

## 12. Résultats mesurés et interprétation
Règles seules, `data/dataset_fictif.csv` (100 messages), détail dans `data/resultats_regles.txt` :

| Langue | Accuracy | Precision | Recall | F1 |
|---|---:|---:|---:|---:|
| Français | 0,85 | 1,00 | 0,70 | 0,82 |
| Anglais | 0,75 | 0,86 | 0,60 | 0,71 |
| Arabe | 0,70 | 0,83 | 0,50 | 0,62 |
| Darija arabe | 0,80 | 1,00 | 0,60 | 0,75 |
| Arabizi | 0,75 | 1,00 | 0,50 | 0,67 |
| **Global** | **0,77** | **0,94** | **0,58** | **0,72** |

29 attaques détectées, 21 ratées, 2 fausses alertes. **Règles + LLM : non mesuré** (aucune clé).

- *Precision* : parmi les alertes, la part de vraies attaques.
- *Recall* : parmi les attaques, la part détectée.
- *F1* : équilibre entre les deux.

Les règles ont été écrites sans consulter ce dataset, rédigé séparément (par un assistant IA), et
n'ont pas été ajustées après la mesure. Si vous les corrigez en regardant les erreurs, ce dataset
devient un jeu de développement : il faudra en écrire un autre pour annoncer un score.

## 13. Limites
- Les règles ratent beaucoup de reformulations (surtout arabe et arabizi) ; les catégories
  `usurpation_identite` (2/22), `secret` (7/22) et `paiement` (10/39) sont faibles.
- La négation est repérée de façon simple et peut être détournée.
- Pas d'analyse des pièces jointes, des liens ni de l'adresse de l'expéditeur.
- Le LLM peut se tromper ou être manipulé ; sa qualité en darija n'est pas testée.
- Un message non détecté n'est pas bloqué par P4.

## 14. Sécurité et confidentialité
- Clé uniquement dans `.env`, jamais affichée ni journalisée.
- Avec une API en ligne, le message quitte l'ordinateur. En offre gratuite Gemini, il peut servir à
  améliorer les produits Google : **données fictives uniquement**.
- Ollama garde tout en local.

## Comparatif des LLM (consulté le 26/12/2026)
| Critère | Gemini `gemini-3.5-flash-lite` | Groq `openai/gpt-oss-20b` | Mistral (plan Experiment) | Ollama `qwen3.5:4b` |
|---|---|---|---|---|
| Prix | Offre gratuite ; payant 0,30 $ / 2,50 $ par million de tokens (entrée/sortie) | Offre gratuite ; payant 0,17 $ / 0,36 $ | Gratuit pour essai | Gratuit |
| Limites | Quota affiché dans AI Studio | La page indique 100 requêtes/jour, sans distinguer clairement gratuit et développeur : à vérifier | Téléphone vérifié ; chiffres non publiés sur la page consultée | Votre machine |
| Français / arabe | Non testé | Non testé | Non testé | Non testé ; 201 langues annoncées pour la famille |
| Darija / arabizi | Non testé | Non testé | Non testé | Non testé |
| Vitesse (non mesurée) | Rapide attendu | Très rapide annoncé (1000 tokens/s) | Non évaluée | Lente sans carte graphique |
| Installation | Une clé | Une clé | Une clé | Ollama + 3,3 à 4 Go |
| Confidentialité | Externe, données réutilisées en gratuit | Externe | Externe, peut servir à l'entraînement | Locale |
| Python | Format compatible OpenAI | Format compatible OpenAI | Format compatible OpenAI | Format compatible OpenAI |

**Recommandation** : Gemini pour la démo (une seule clé, pas de téléchargement), les règles servant de
secours. Ollama si les données ne doivent pas sortir de l'ordinateur.

Sources : [prix Gemini](https://aistudio.google.com/docs/pricing),
[compatibilité Gemini](https://ai.google.dev/gemini-api/docs/openai),
[modèles Groq](https://console.groq.com/docs/models), [limites Groq](https://console.groq.com/docs/rate-limits),
[essai Mistral](https://help.mistral.ai/en/articles/455206-how-can-i-try-the-api-for-free-with-the-experiment-plan),
[qwen3.5 sur Ollama](https://ollama.com/library/qwen3.5)
