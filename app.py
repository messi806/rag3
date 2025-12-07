"""
Page principale de l'application
Gère l'authentification et redirige vers les autres pages
"""

import streamlit as st
from utils.auth import init_session_state, login
from components.sidebar import render_sidebar
from components.navbar import render_navbar
from app_config import PAGE_TITLE, PAGE_ICON, APP_LAYOUT, APP_NAME

# Configuration de la page
st.set_page_config(
    page_title=PAGE_TITLE,
    page_icon=PAGE_ICON,
    layout=APP_LAYOUT,
    initial_sidebar_state="collapsed",
    menu_items={
        'Get Help': None,
        'Report a bug': None,
        'About': f"# {APP_NAME}\nApplication M2S"
    }
)

# Masquer la sidebar sur la page d'authentification
def hide_sidebar():
    """Cache la sidebar"""
    st.markdown("""
    <style>
        [data-testid="stSidebar"] {
            display: none;
        }
    </style>
    """, unsafe_allow_html=True)

# Chargement des styles CSS personnalisés
def load_css():
    """Charge le fichier CSS personnalisé"""
    with open('.streamlit/style.css') as f:
        st.markdown(f'<style>{f.read()}</style>', unsafe_allow_html=True)

load_css()

# Initialisation de la session state
init_session_state()

# Page principale
def main():
    if not st.session_state.authenticated:
        # Masquer la sidebar sur la page de connexion
        hide_sidebar()
        
        # Page de connexion
        st.title("🔐 Page d'Authentification")
        st.markdown("---")
        
        with st.form("login_form"):
            st.subheader("Connexion")
            
            username = st.text_input("Nom d'utilisateur", placeholder="Entrez votre nom d'utilisateur")
            password = st.text_input("Mot de passe", type="password", placeholder="Entrez votre mot de passe")
            
            submit_button = st.form_submit_button("Se connecter", use_container_width=True)
            
            if submit_button:
                if username and password:
                    if login(username, password):
                        st.session_state.authenticated = True
                        st.session_state.username = username
                        st.success(f"Bienvenue {username} !")
                        st.rerun()
                    else:
                        st.error("❌ Nom d'utilisateur ou mot de passe incorrect")
                else:
                    st.warning("⚠️ Veuillez remplir tous les champs")
    
    else:
        # Page après authentification - Accueil
        render_navbar()
        render_sidebar()
        
        st.title(f"🏠 Bienvenue {st.session_state.username} !")
        st.markdown("---")
        
        st.success("✅ Vous êtes connecté avec succès")
        
        # Colonnes pour les actions rapides
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric("📊 Dashboard", "Accéder", "→")
            if st.button("Voir Dashboard", use_container_width=True):
                st.switch_page("pages/1_Dashboard.py")
        
        with col2:
            st.metric("📄 Documents", "Gérer", "→")
            if st.button("Voir Documents", use_container_width=True):
                st.switch_page("pages/2_Documents.py")
        
        with col3:
            if st.session_state.get('user_role') == 'admin':
                st.metric("⚙️ Admin", "Paramètres", "→")
                if st.button("Paramètres Admin", use_container_width=True):
                    st.switch_page("pages/3_Admin.py")

if __name__ == "__main__":
    main()

