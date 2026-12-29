# WIQAYA (version intégrée B1 + B2 + B3)
Traçage et blocage des instructions cachées entre agents IA. Données entièrement fictives.

    lancer.bat (Windows) ou python -m streamlit run app.py
    python -m unittest discover tests        # tests B1 et B3
    python evaluation.py [fichier.json]      # avec et sans WIQAYA
    cd b2_securite && python -m unittest     # tests B2

| Dossier ou fichier | Binôme |
|---|---|
| agents/, simulation/, data/, main.py | B1 |
| b2_securite/ | B2 |
| integration.py, app.py, rapport.py, evaluation.py, livrables/ | B3 |

`main.py` reste la démo console de B1, avec son détecteur provisoire. La démo officielle est `app.py`.
Voir docs/GUIDE_INSTALLATION.md, docs/VERIFICATION_B1_B2.md et docs/SCENARIO.md.

Interface : `app.py` (actions), `vues.py` (affichage), `style.css` (style et mouvement), `static/` (polices).
