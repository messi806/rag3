"""
Composant de navigation (navbar)
Barre de navigation réutilisable pour toutes les pages
"""

import streamlit as st
from utils.auth import logout, is_admin


def render_navbar():
    """Affiche la barre de navigation"""
    if st.session_state.get('authenticated', False):
        col1, col2, col3 = st.columns([3, 1, 1])
        
        with col1:
            st.markdown(f"### 👤 {st.session_state.username}")
            if is_admin():
                st.caption("🔑 Administrateur")
            else:
                st.caption("👤 Utilisateur")
        
        with col2:
            if st.button("🏠 Accueil", use_container_width=True):
                st.switch_page("app.py")
        
        with col3:
            if st.button("🚪 Déconnexion", use_container_width=True, type="secondary"):
                logout()
        
        st.markdown("---")



