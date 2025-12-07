"""
Module d'authentification
Gère toutes les fonctions liées à l'authentification des utilisateurs
"""

import streamlit as st
from utils.database import get_user_by_username, verify_password, get_user_by_email


def init_session_state():
    """Initialise les variables de session pour l'authentification"""
    if 'authenticated' not in st.session_state:
        st.session_state.authenticated = False
    if 'username' not in st.session_state:
        st.session_state.username = None
    if 'user_role' not in st.session_state:
        st.session_state.user_role = None
    if 'user_id' not in st.session_state:
        st.session_state.user_id = None
    if 'user_email' not in st.session_state:
        st.session_state.user_email = None
    if 'user_fullname' not in st.session_state:
        st.session_state.user_fullname = None
    if 'user_direction' not in st.session_state:
        st.session_state.user_direction = None


def login(username: str, password: str) -> bool:
    """
    Fonction de vérification des identifiants depuis la base de données JSON
    
    Args:
        username: Nom d'utilisateur (peut être email, fullname, ou nom+prenom)
        password: Mot de passe
        
    Returns:
        True si les identifiants sont valides, False sinon
    """
    # Vérifier le mot de passe
    if not verify_password(username, password):
        return False
    
    # Récupérer les informations de l'utilisateur
    user = get_user_by_username(username)
    if not user:
        return False
    
    # Stocker les informations dans la session
    st.session_state.user_id = user.get('id')
    st.session_state.username = user.get('fullname') or f"{user.get('nom')} {user.get('prenom')}"
    st.session_state.user_role = user.get('role')
    st.session_state.user_email = user.get('email')
    st.session_state.user_fullname = user.get('fullname')
    st.session_state.user_direction = user.get('direction')
    
    return True


def logout():
    """Fonction pour déconnecter l'utilisateur"""
    st.session_state.authenticated = False
    st.session_state.username = None
    st.session_state.user_role = None
    st.session_state.user_id = None
    st.session_state.user_email = None
    st.session_state.user_fullname = None
    st.session_state.user_direction = None
    st.rerun()


def require_auth():
    """
    Décorateur pour protéger les pages qui nécessitent une authentification
    
    Usage:
        @require_auth()
        def my_page():
            ...
    """
    def decorator(func):
        def wrapper(*args, **kwargs):
            if not st.session_state.get('authenticated', False):
                st.error("🔒 Vous devez être connecté pour accéder à cette page")
                st.info("Veuillez vous connecter depuis la page d'accueil")
                return
            return func(*args, **kwargs)
        return wrapper
    return decorator


def is_admin() -> bool:
    """Vérifie si l'utilisateur connecté est un administrateur"""
    return st.session_state.get('user_role') == 'admin'

