"""
Page Dashboard
Affiche les statistiques et métriques principales
"""

import streamlit as st
import os
from utils.auth import init_session_state, require_auth
from components.sidebar import render_sidebar
from components.navbar import render_navbar

# Chemin de l'icône (depuis le répertoire racine)
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ICON_PATH = os.path.join(BASE_DIR, "ICONE.png")

# Configuration de la page
st.set_page_config(
    page_title="M2S - Dashboard",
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
st.title("📊 Dashboard")
st.markdown("---")

# Métriques principales
col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric("Utilisateurs", "1,234", "+12%")

with col2:
    st.metric("Documents", "5,678", "+8%")

with col3:
    st.metric("Requêtes", "9,012", "+15%")

with col4:
    st.metric("Taux de réussite", "94%", "+2%")

st.markdown("---")

# Graphiques (exemple)
col1, col2 = st.columns(2)

with col1:
    st.subheader("📈 Activité récente")
    st.line_chart({
        "Lun": [20, 25, 30],
        "Mar": [22, 28, 32],
        "Mer": [25, 30, 35],
        "Jeu": [23, 27, 31],
        "Ven": [26, 32, 38]
    })

with col2:
    st.subheader("📊 Répartition")
    st.bar_chart({
        "Catégorie A": [45],
        "Catégorie B": [30],
        "Catégorie C": [25]
    })

