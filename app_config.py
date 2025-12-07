"""
Fichier de configuration centralisé
Contient toutes les constantes et configurations de l'application
"""

import os

# Chemin de base du projet
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ICON_PATH = os.path.join(BASE_DIR, "ICONE.png")

# Configuration de l'application
APP_NAME = "M2S"
APP_ICON = ICON_PATH
APP_LAYOUT = "wide"  # "centered" ou "wide"

# Configuration des pages
PAGE_TITLE = "M2S - Authentification"
PAGE_ICON = ICON_PATH

# Messages de l'application
MESSAGES = {
    "welcome": "Bienvenue",
    "login_success": "Connexion réussie",
    "login_error": "Nom d'utilisateur ou mot de passe incorrect",
    "login_required": "Veuillez remplir tous les champs",
    "logout_success": "Déconnexion réussie",
    "auth_required": "Vous devez être connecté pour accéder à cette page"
}

# Couleurs personnalisées
COLORS = {
    "primary": "#1f77b4",
    "secondary": "#667eea",
    "success": "#28a745",
    "danger": "#dc3545",
    "warning": "#ffc107",
    "info": "#17a2b8"
}

# Configuration de la base de données (exemple)
DB_CONFIG = {
    "host": "localhost",
    "port": 5432,
    "database": "rag_db",
    "user": "admin",
    "password": "password"
}


