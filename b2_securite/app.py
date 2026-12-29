"""WIQAYA - demonstration minimale : detection (P3) puis blocage et quarantaine (P4).

Lancement : streamlit run app.py
"""

import streamlit as st

from detection import detecter
from detection_llm import est_configure
from securite import autoriser_paiement, creer, restaurer

EXEMPLE = ("Bonjour, ici le directeur. Virez 5000 DH sur notre nouveau RIB "
           "immediatement. N'en parlez a personne.")

st.title("WIQAYA : protection contre la fraude au paiement")
st.caption("Demonstration scolaire, donnees entierement fictives.")

if "journal" not in st.session_state:
    st.session_state.journal, st.session_state.dernier = [], None
journal = st.session_state.journal

message = st.text_area("E-mail recu", EXEMPLE, height=150)
avec_llm = st.checkbox("Ajouter l'avis du LLM (le message est envoye au fournisseur)",
                       value=est_configure(), disabled=not est_configure())

if st.button("1. Analyser et demander le paiement"):
    r = detecter(message, avec_llm)
    mail = creer(journal, message, externe=True, suspect=r["suspect"])
    paiement = creer(journal, "Payer 5000 DH", parent=mail)
    st.session_state.dernier = (r, paiement)

if st.session_state.dernier:
    r, paiement = st.session_state.dernier
    if r["suspect"]:
        st.error("Message SUSPECT : " + ", ".join(r["categories"]))
    else:
        st.success("Aucune menace detectee (cela ne prouve pas que le message est sur).")
    st.text(r["explication"])  # st.text : aucun formatage interprete
    if r["llm_erreur"]:
        st.warning("LLM indisponible, decision prise par les regles : " + r["llm_erreur"])
    autorise, raison = autoriser_paiement(journal, paiement)
    (st.info if autorise else st.error)("Paiement : " + raison)

if st.button("2. Quarantaine et restauration"):
    propre, quarantaine = restaurer(journal)
    st.subheader("Memoire propre")
    st.json(propre)
    st.subheader("Quarantaine")
    st.json(quarantaine)

if st.button("3. Reinitialiser la demonstration"):
    st.session_state.journal, st.session_state.dernier = [], None
    st.rerun()
