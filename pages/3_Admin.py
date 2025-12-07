"""
Page Administration
Page réservée aux administrateurs
"""

import streamlit as st
import os
import secrets
import string
from utils.auth import init_session_state, is_admin
from utils.database import get_all_users, add_user, update_user, delete_user, reset_user_password, get_user_by_id, load_passwords, save_passwords
from components.sidebar import render_sidebar
from components.navbar import render_navbar


def generate_random_password(length: int = 12) -> str:
    """Génère un mot de passe aléatoire sécurisé"""
    alphabet = string.ascii_letters + string.digits + "!@#$%&*"
    password = ''.join(secrets.choice(alphabet) for _ in range(length))
    return password

# Chemin de l'icône (depuis le répertoire racine)
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ICON_PATH = os.path.join(BASE_DIR, "ICONE.png")

# Configuration de la page
st.set_page_config(
    page_title="M2S - Administration",
    page_icon=ICON_PATH,
    layout="wide"
)

# Initialisation et vérification de l'authentification
init_session_state()

if not st.session_state.get('authenticated', False):
    st.error("🔒 Vous devez être connecté pour accéder à cette page")
    st.info("Veuillez vous connecter depuis la page d'accueil")
    st.stop()

if not is_admin():
    st.error("🚫 Accès refusé")
    st.warning("Cette page est réservée aux administrateurs")
    st.stop()

# Affichage des composants
render_navbar()
render_sidebar()

# Contenu de la page
st.title("⚙️ Administration")
st.markdown("---")

# Onglets pour différentes sections admin
tab1, tab2, tab3, tab4 = st.tabs(["📊 Dashboard", "👥 Utilisateurs", "⚙️ Paramètres", "📋 Logs"])

with tab1:
    st.subheader("📊 Tableau de bord Administrateur")
    
    # Métriques principales
    col1, col2, col3, col4 = st.columns(4)
    
    # Compter les utilisateurs réels depuis la base de données
    total_users = len(get_all_users())
    admin_users = len([u for u in get_all_users() if u.get('role') == 'admin'])
    regular_users = len([u for u in get_all_users() if u.get('role') == 'user'])
    other_users = total_users - admin_users - regular_users
    
    with col1:
        st.metric("👥 Total Utilisateurs", total_users, f"{total_users} actifs")
    
    with col2:
        st.metric("🔑 Administrateurs", admin_users)
    
    with col3:
        st.metric("👤 Utilisateurs", regular_users)
    
    with col4:
        st.metric("📊 Autres rôles", other_users)
    
    st.markdown("---")
    
    # Graphiques
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("📈 Répartition par rôle")
        users_by_role = {}
        for user in get_all_users():
            role = user.get('role', 'Non défini')
            users_by_role[role] = users_by_role.get(role, 0) + 1
        
        if users_by_role:
            st.bar_chart(users_by_role)
        else:
            st.info("Aucune donnée disponible")
    
    with col2:
        st.subheader("🏢 Répartition par direction")
        users_by_direction = {}
        for user in get_all_users():
            direction = user.get('direction', 'Non définie')
            users_by_direction[direction] = users_by_direction.get(direction, 0) + 1
        
        if users_by_direction:
            st.bar_chart(users_by_direction)
        else:
            st.info("Aucune donnée disponible")
    
    st.markdown("---")
    
    # Tableau récapitulatif des utilisateurs
    st.subheader("📋 Vue d'ensemble des utilisateurs")
    users_summary = []
    for user in get_all_users():
        users_summary.append({
            "ID": user.get('id'),
            "Nom complet": user.get('fullname'),
            "Email": user.get('email'),
            "Rôle": user.get('role'),
            "Direction": user.get('direction')
        })
    
    if users_summary:
        st.dataframe(
            users_summary,
            use_container_width=True,
            hide_index=True
        )
    else:
        st.info("Aucun utilisateur trouvé")

with tab2:
    st.subheader("Gestion des utilisateurs")
    
    # Charger les utilisateurs depuis la base de données
    users = get_all_users()
    
    if users:
        # Afficher les utilisateurs dans un tableau
        st.dataframe(
            users,
            use_container_width=True,
            column_config={
                "id": "ID",
                "nom": "Nom",
                "prenom": "Prénom",
                "fullname": "Nom complet",
                "email": "Email",
                "role": "Rôle",
                "direction": "Direction"
            }
        )
    else:
        st.info("Aucun utilisateur trouvé")
    
    st.markdown("---")
    
    # Créer des colonnes pour organiser les actions
    col_add, col_reset, col_delete = st.columns(3)
    
    # Formulaire pour ajouter un utilisateur
    with col_add:
        with st.expander("➕ Ajouter un utilisateur", expanded=False):
            with st.form("add_user_form"):
                new_nom = st.text_input("Nom *", key="add_nom")
                new_prenom = st.text_input("Prénom *", key="add_prenom")
                new_email = st.text_input("Email *", key="add_email")
                new_fullname = st.text_input("Nom complet", key="add_fullname")
                new_role = st.selectbox("Rôle *", ["admin", "user", "equipe energie"], key="add_role")
                new_direction = st.text_input("Direction *", key="add_direction")
                new_password = st.text_input("Mot de passe *", type="password", key="add_password")
                
                if st.form_submit_button("✅ Ajouter", use_container_width=True):
                    if new_nom and new_prenom and new_email and new_role and new_direction and new_password:
                        # Créer le fullname si non fourni
                        if not new_fullname:
                            new_fullname = f"{new_nom} {new_prenom}"
                        
                        user_data = {
                            "nom": new_nom.lower(),
                            "prenom": new_prenom.lower(),
                            "fullname": new_fullname,
                            "role": new_role,
                            "email": new_email.lower(),
                            "direction": new_direction
                        }
                        
                        if add_user(user_data):
                            # Ajouter le mot de passe (sera automatiquement hashé)
                            passwords = load_passwords()
                            passwords[new_email.lower()] = new_password
                            passwords[new_fullname.lower()] = new_password
                            # save_passwords hash automatiquement les nouveaux mots de passe
                            save_passwords(passwords, hash_new_passwords=True)
                            
                            st.success(f"✅ Utilisateur {new_fullname} ajouté avec succès!")
                            st.rerun()
                        else:
                            st.error("❌ Erreur lors de l'ajout de l'utilisateur")
                    else:
                        st.warning("⚠️ Veuillez remplir tous les champs obligatoires (*)")
    
    # Réinitialiser le mot de passe d'un utilisateur
    with col_reset:
        if users:
            with st.expander("🔑 Réinitialiser mot de passe", expanded=False):
                user_options_reset = [f"{u['id']} - {u['fullname']}" for u in users]
                selected_user_reset = st.selectbox(
                    "Sélectionner un utilisateur",
                    user_options_reset,
                    key="reset_select"
                )
                
                # Initialiser le mot de passe généré dans session_state si nécessaire
                if 'generated_password_reset' not in st.session_state:
                    st.session_state.generated_password_reset = ""
                
                # Option pour générer un mot de passe aléatoire (en dehors du formulaire)
                col_pass, col_gen = st.columns([3, 1])
                with col_pass:
                    # Utiliser le mot de passe généré s'il existe
                    default_value = st.session_state.generated_password_reset if st.session_state.generated_password_reset else ""
                    new_password_reset = st.text_input(
                        "Nouveau mot de passe *",
                        type="password",
                        value=default_value,
                        key="reset_password"
                    )
                with col_gen:
                    st.write("")  # Espacement
                    if st.button("🎲 Générer", key="gen_password", use_container_width=True):
                        generated = generate_random_password()
                        st.session_state.generated_password_reset = generated
                        st.rerun()
                
                # Formulaire pour réinitialiser
                with st.form("reset_password_form"):
                    if st.form_submit_button("🔄 Réinitialiser", use_container_width=True):
                        # Récupérer la valeur actuelle du champ
                        current_password = st.session_state.get('reset_password', '')
                        if not current_password and st.session_state.get('generated_password_reset'):
                            current_password = st.session_state.generated_password_reset
                        
                        if current_password:
                            user_id_reset = int(selected_user_reset.split(" - ")[0])
                            user = get_user_by_id(user_id_reset)
                            
                            if user and reset_user_password(user_id_reset, current_password):
                                st.success(f"✅ Mot de passe de {user['fullname']} réinitialisé avec succès!")
                                st.info(f"📋 Nouveau mot de passe: `{current_password}`")
                                # Réinitialiser le mot de passe généré
                                if 'generated_password_reset' in st.session_state:
                                    st.session_state.generated_password_reset = ""
                                st.rerun()
                            else:
                                st.error("❌ Erreur lors de la réinitialisation")
                        else:
                            st.warning("⚠️ Veuillez entrer un nouveau mot de passe")
    
    # Supprimer un utilisateur
    with col_delete:
        if users:
            with st.expander("🗑️ Supprimer un utilisateur", expanded=False):
                with st.form("delete_user_form"):
                    user_options_delete = [f"{u['id']} - {u['fullname']} ({u['email']})" for u in users]
                    selected_user_delete = st.selectbox(
                        "Sélectionner un utilisateur",
                        user_options_delete,
                        key="delete_select"
                    )
                    
                    # Afficher un avertissement
                    st.warning("⚠️ Cette action est irréversible!")
                    
                    if st.form_submit_button("🗑️ Supprimer", use_container_width=True, type="secondary"):
                        user_id_delete = int(selected_user_delete.split(" - ")[0])
                        user = get_user_by_id(user_id_delete)
                        
                        if user and delete_user(user_id_delete):
                            st.success(f"✅ Utilisateur {user['fullname']} supprimé avec succès!")
                            st.rerun()
                        else:
                            st.error("❌ Erreur lors de la suppression")

with tab2:
    st.subheader("Paramètres de l'application")
    
    st.write("**Configuration générale**")
    app_name = st.text_input("Nom de l'application", value="RAG Application")
    app_theme = st.selectbox("Thème", ["Light", "Dark", "Auto"])
    
    st.write("**Configuration de la base de données**")
    db_host = st.text_input("Host", value="localhost")
    db_port = st.number_input("Port", value=5432)
    
    if st.button("💾 Sauvegarder les paramètres"):
        st.success("Paramètres sauvegardés avec succès!")

with tab3:
    st.subheader("Logs système")
    
    # Exemple de logs
    logs = [
        "2024-01-15 10:30:00 - INFO - Utilisateur admin connecté",
        "2024-01-15 10:25:00 - WARNING - Tentative de connexion échouée",
        "2024-01-15 10:20:00 - INFO - Document uploadé",
    ]
    
    for log in logs:
        st.code(log)

