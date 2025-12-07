# RAG Application - Structure du Projet

## 📁 Structure des fichiers

```
rag3/
├── .streamlit/              # Configuration Streamlit
│   ├── config.toml          # Configuration du thème et du serveur
│   └── style.css            # Styles CSS personnalisés
│
├── components/               # Composants réutilisables
│   ├── __init__.py
│   ├── navbar.py            # Barre de navigation
│   └── sidebar.py           # Menu latéral
│
├── pages/                    # Pages de l'application (multi-pages Streamlit)
│   ├── 1_Dashboard.py       # Page Dashboard
│   ├── 2_Documents.py       # Page Documents
│   └── 3_Admin.py           # Page Administration (admin uniquement)
│
├── utils/                    # Utilitaires et fonctions partagées
│   ├── __init__.py
│   └── auth.py              # Fonctions d'authentification
│
├── app.py                    # Page principale (authentification)
├── config.py                 # Configuration centralisée
├── requirements.txt          # Dépendances Python
└── README.md                 # Documentation
```

## 🎨 Gestion du Style et du Design

### 1. **Configuration du thème** (`.streamlit/config.toml`)
- Définit les couleurs principales, la police, etc.
- Configuration du serveur Streamlit

### 2. **Styles CSS personnalisés** (`.streamlit/style.css`)
- Styles globaux pour toute l'application
- Personnalisation des composants Streamlit
- Animations et transitions

### 3. **Configuration centralisée** (`config.py`)
- Constantes de l'application
- Messages
- Couleurs personnalisées
- Configuration de la base de données

## 🔐 Authentification

L'authentification est gérée dans `utils/auth.py` :
- `init_session_state()` : Initialise les variables de session
- `login()` : Vérifie les identifiants
- `logout()` : Déconnecte l'utilisateur
- `is_admin()` : Vérifie si l'utilisateur est admin

## 📄 Pages

### Page principale (`app.py`)
- Gère l'authentification
- Redirige vers les autres pages après connexion

### Pages dans `pages/`
Streamlit détecte automatiquement les fichiers dans le dossier `pages/` et les ajoute au menu de navigation. Le préfixe numérique (1_, 2_, 3_) détermine l'ordre d'affichage.

## 🧩 Composants réutilisables

### `components/navbar.py`
- Barre de navigation en haut de page
- Affiche le nom d'utilisateur et le bouton de déconnexion

### `components/sidebar.py`
- Menu latéral avec navigation
- Options différentes selon le rôle (admin/user)

## 🚀 Utilisation

1. **Installer les dépendances** :
   ```bash
   pip install -r requirements.txt
   ```

2. **Lancer l'application** :
   ```bash
   streamlit run app.py
   ```

3. **Comptes de test** :
   - Admin : `admin` / `admin123`
   - User : `user` / `user123`

## 📝 Bonnes pratiques implémentées

✅ **Séparation des responsabilités** : Chaque module a un rôle spécifique  
✅ **Style centralisé** : CSS dans un fichier séparé  
✅ **Composants réutilisables** : Navbar et Sidebar réutilisables  
✅ **Configuration centralisée** : Toutes les constantes dans `config.py`  
✅ **Multi-pages** : Structure prête pour plusieurs pages  
✅ **Authentification modulaire** : Logique d'auth séparée et réutilisable  
✅ **Gestion des rôles** : Support admin/user  

## 🔄 Ajouter une nouvelle page

1. Créer un fichier dans `pages/` avec le préfixe numérique :
   ```
   pages/4_MaPage.py
   ```

2. Importer les composants nécessaires :
   ```python
   from utils.auth import init_session_state
   from components.sidebar import render_sidebar
   from components.navbar import render_navbar
   ```

3. Vérifier l'authentification et afficher les composants

## 🎨 Personnaliser le style

Modifier `.streamlit/style.css` pour personnaliser l'apparence de l'application.

## ⚙️ Configuration

Modifier `.streamlit/config.toml` pour changer le thème Streamlit.



