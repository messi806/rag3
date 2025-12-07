"""
Page Documents
Gestion et affichage des documents
"""

import streamlit as st
import os
from utils.auth import init_session_state
from components.sidebar import render_sidebar
from components.navbar import render_navbar

# Chemin de l'icône (depuis le répertoire racine)
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ICON_PATH = os.path.join(BASE_DIR, "ICONE.png")

# Configuration de la page
st.set_page_config(
    page_title="M2S - Documents",
    page_icon=ICON_PATH,
    layout="wide"
)

# Initialisation et vérification de l'authentification
init_session_state()

if not st.session_state.get('authenticated', False):
    st.error("🔒 Vous devez être connecté pour accéder à cette page")
    st.info("Veuillez vous connecter depuis la page d'accueil")
    st.stop()

# Affichage des composants
render_navbar()
render_sidebar()

# Contenu de la page
st.title("📄 Documents")
st.markdown("---")

# Onglets pour différentes vues
tab1, tab2, tab3 = st.tabs(["📋 Liste", "📤 Upload", "🔍 Recherche"])

with tab1:
    st.subheader("Liste des documents")
    
    # Exemple de données
    documents = [
        {"nom": "Document 1", "type": "PDF", "taille": "2.5 MB", "date": "2024-01-15"},
        {"nom": "Document 2", "type": "DOCX", "taille": "1.8 MB", "date": "2024-01-14"},
        {"nom": "Document 3", "type": "PDF", "taille": "3.2 MB", "date": "2024-01-13"},
    ]
    
    for doc in documents:
        with st.expander(f"📄 {doc['nom']} - {doc['type']}"):
            col1, col2, col3 = st.columns(3)
            with col1:
                st.write(f"**Type:** {doc['type']}")
            with col2:
                st.write(f"**Taille:** {doc['taille']}")
            with col3:
                st.write(f"**Date:** {doc['date']}")
            if st.button(f"Télécharger {doc['nom']}", key=f"dl_{doc['nom']}"):
                st.success(f"Téléchargement de {doc['nom']}...")

with tab2:
    st.subheader("Upload de documents")
    
    uploaded_file = st.file_uploader(
        "Choisissez un fichier",
        type=['pdf', 'docx', 'txt', 'md'],
        help="Formats supportés: PDF, DOCX, TXT, MD"
    )
    
    if uploaded_file is not None:
        st.success(f"Fichier {uploaded_file.name} uploadé avec succès!")
        st.write(f"**Taille:** {uploaded_file.size} bytes")
        st.write(f"**Type:** {uploaded_file.type}")

with tab3:
    st.subheader("Recherche de documents")
    
    search_query = st.text_input("Rechercher un document", placeholder="Entrez votre recherche...")
    
    if search_query:
        st.info(f"Résultats pour: '{search_query}'")
        # Ici vous pouvez ajouter votre logique de recherche
        st.write("Aucun résultat trouvé pour le moment.")

