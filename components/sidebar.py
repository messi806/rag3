"""
Composant de barre latérale (sidebar)
Menu de navigation latéral réutilisable
"""

import streamlit as st
from utils.auth import logout, is_admin


def render_sidebar():
    """Affiche la barre latérale avec le menu de navigation"""
    if st.session_state.get('authenticated', False):
        with st.sidebar:
            st.title("📋 Menu")
            st.markdown("---")
            
            # Informations utilisateur
            st.markdown(f"**👤 {st.session_state.username}**")
            if st.session_state.get('user_email'):
                st.caption(f"📧 {st.session_state.user_email}")
            if st.session_state.get('user_direction'):
                st.caption(f"🏢 {st.session_state.user_direction}")
            if is_admin():
                st.badge("🔑 Admin")
            st.markdown("---")
            
            # Menu de navigation
            st.subheader("Navigation")
            
            if st.button("🏠 Accueil", use_container_width=True):
                st.switch_page("app.py")
            
            if st.button("📊 Dashboard", use_container_width=True):
                st.switch_page("pages/1_Dashboard.py")
            
            if st.button("📄 Documents", use_container_width=True):
                st.switch_page("pages/2_Documents.py")
            
            if st.button("📚 Sensibilisation", use_container_width=True):
                st.switch_page("pages/4_Sensibilisation.py")
            
            # Options admin uniquement
            if is_admin():
                st.markdown("---")
                st.subheader("🔑 Administration")
                if st.button("⚙️ Paramètres", use_container_width=True):
                    st.switch_page("pages/3_Admin.py")
            
            st.markdown("---")
            
            # Bouton de déconnexion
            if st.button("🚪 Se déconnecter", use_container_width=True, type="secondary"):
                logout()

