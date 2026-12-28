# Guide d'installation
1. Installer Python 3.10 ou plus.
2. Dans le dossier WIQAYA : `python -m venv .venv`
3. Activer : `.venv\Scripts\activate` (Windows) ou `source .venv/bin/activate` (Linux, Mac).
4. `pip install -r requirements.txt`
5. `streamlit run app.py`

LLM (facultatif) : copier `.env.example` en `.env` et y mettre la clé. Ne jamais partager `.env`.
Sans clé, tout fonctionne avec les règles.

GitHub : créer un dépôt vide, puis `git init`, `git add .`, `git commit -m "WIQAYA"`,
`git remote add origin <adresse>`, `git push -u origin HEAD`.

## LLM local avec Ollama
- Windows : double-cliquer sur `installer_ollama.bat`.
- Linux ou macOS : installer Ollama, puis `sh installer_ollama.sh`.
- Dans l'application, activer « Utiliser le LLM ».
- Si un fichier `.env` existe déjà, il est conservé : y recopier le contenu de `ollama.env`.
