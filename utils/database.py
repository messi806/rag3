"""
Module de gestion de la base de données JSON
Gère les opérations CRUD sur les utilisateurs
"""

import json
import os
from typing import Dict, List, Optional
from utils.password_manager import hash_password, verify_password_hash, is_hashed


# Chemins des fichiers JSON
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
USERS_FILE = os.path.join(BASE_DIR, "data", "users.json")
PASSWORDS_FILE = os.path.join(BASE_DIR, "data", "passwords.json")


def load_users() -> List[Dict]:
    """Charge la liste des utilisateurs depuis le fichier JSON"""
    try:
        with open(USERS_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    except FileNotFoundError:
        return []
    except json.JSONDecodeError:
        return []


def save_users(users: List[Dict]) -> bool:
    """Sauvegarde la liste des utilisateurs dans le fichier JSON"""
    try:
        with open(USERS_FILE, 'w', encoding='utf-8') as f:
            json.dump(users, f, indent=4, ensure_ascii=False)
        return True
    except Exception as e:
        print(f"Erreur lors de la sauvegarde: {e}")
        return False


def load_passwords() -> Dict[str, str]:
    """Charge les mots de passe depuis le fichier JSON"""
    try:
        with open(PASSWORDS_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    except FileNotFoundError:
        return {}
    except json.JSONDecodeError:
        return {}


def save_passwords(passwords: Dict[str, str], hash_new_passwords: bool = True) -> bool:
    """
    Sauvegarde les mots de passe dans le fichier JSON
    
    Args:
        passwords: Dictionnaire des mots de passe
        hash_new_passwords: Si True, hash les mots de passe non hashés
    """
    try:
        # Hasher les mots de passe qui ne le sont pas encore
        if hash_new_passwords:
            hashed_passwords = {}
            for key, value in passwords.items():
                if is_hashed(value):
                    # Déjà hashé, garder tel quel
                    hashed_passwords[key] = value
                else:
                    # Hasher le mot de passe
                    hashed_passwords[key] = hash_password(value)
            passwords = hashed_passwords
        
        with open(PASSWORDS_FILE, 'w', encoding='utf-8') as f:
            json.dump(passwords, f, indent=4, ensure_ascii=False)
        return True
    except Exception as e:
        print(f"Erreur lors de la sauvegarde: {e}")
        return False


def get_user_by_email(email: str) -> Optional[Dict]:
    """Récupère un utilisateur par son email"""
    users = load_users()
    for user in users:
        if user.get('email', '').lower() == email.lower():
            return user
    return None


def get_user_by_id(user_id: int) -> Optional[Dict]:
    """Récupère un utilisateur par son ID"""
    users = load_users()
    for user in users:
        if user.get('id') == user_id:
            return user
    return None


def get_user_by_username(username: str) -> Optional[Dict]:
    """
    Récupère un utilisateur par son nom d'utilisateur
    Le nom d'utilisateur peut être l'email, le fullname, ou une combinaison nom+prenom
    """
    users = load_users()
    username_lower = username.lower()
    
    for user in users:
        # Vérifier l'email
        if user.get('email', '').lower() == username_lower:
            return user
        # Vérifier le fullname
        if user.get('fullname', '').lower() == username_lower:
            return user
        # Vérifier nom + prenom
        nom_prenom = f"{user.get('nom', '')} {user.get('prenom', '')}".lower()
        if nom_prenom == username_lower:
            return user
        # Vérifier prenom + nom
        prenom_nom = f"{user.get('prenom', '')} {user.get('nom', '')}".lower()
        if prenom_nom == username_lower:
            return user
    
    return None


def verify_password(username: str, password: str) -> bool:
    """
    Vérifie le mot de passe d'un utilisateur de manière sécurisée
    Le username peut être l'email, le fullname, ou nom+prenom
    
    Supporte les mots de passe hashés (bcrypt) et en clair (pour migration)
    """
    user = get_user_by_username(username)
    if not user:
        return False
    
    passwords = load_passwords()
    email = user.get('email', '').lower()
    fullname = user.get('fullname', '').lower()
    
    # Essayer avec l'email comme clé
    if email in passwords:
        stored_password = passwords[email]
        # Si c'est un hash, utiliser verify_password_hash
        if is_hashed(stored_password):
            if verify_password_hash(stored_password, password):
                return True
        # Sinon, comparaison directe (pour migration)
        elif stored_password == password:
            return True
    
    # Essayer avec le fullname comme clé
    if fullname in passwords:
        stored_password = passwords[fullname]
        if is_hashed(stored_password):
            if verify_password_hash(stored_password, password):
                return True
        elif stored_password == password:
            return True
    
    # Essayer avec le username comme clé (fallback)
    username_key = username.lower()
    if username_key in passwords:
        stored_password = passwords[username_key]
        if is_hashed(stored_password):
            if verify_password_hash(stored_password, password):
                return True
        elif stored_password == password:
            return True
    
    return False


def get_all_users() -> List[Dict]:
    """Récupère tous les utilisateurs"""
    return load_users()


def add_user(user_data: Dict) -> bool:
    """Ajoute un nouvel utilisateur"""
    users = load_users()
    
    # Générer un nouvel ID
    if users:
        new_id = max(user.get('id', 0) for user in users) + 1
    else:
        new_id = 1
    
    user_data['id'] = new_id
    users.append(user_data)
    
    return save_users(users)


def update_user(user_id: int, user_data: Dict) -> bool:
    """Met à jour un utilisateur existant"""
    users = load_users()
    
    for i, user in enumerate(users):
        if user.get('id') == user_id:
            users[i] = {**user, **user_data, 'id': user_id}
            return save_users(users)
    
    return False


def delete_user(user_id: int) -> bool:
    """Supprime un utilisateur et ses mots de passe associés"""
    users = load_users()
    user_to_delete = None
    
    # Trouver l'utilisateur à supprimer
    for user in users:
        if user.get('id') == user_id:
            user_to_delete = user
            break
    
    if not user_to_delete:
        return False
    
    # Supprimer l'utilisateur
    users = [user for user in users if user.get('id') != user_id]
    if not save_users(users):
        return False
    
    # Supprimer les mots de passe associés
    passwords = load_passwords()
    email = user_to_delete.get('email', '').lower()
    fullname = user_to_delete.get('fullname', '').lower()
    
    if email in passwords:
        del passwords[email]
    if fullname in passwords:
        del passwords[fullname]
    
    save_passwords(passwords, hash_new_passwords=False)
    return True


def reset_user_password(user_id: int, new_password: str) -> bool:
    """
    Réinitialise le mot de passe d'un utilisateur
    
    Args:
        user_id: ID de l'utilisateur
        new_password: Nouveau mot de passe (sera hashé automatiquement)
        
    Returns:
        True si la réinitialisation a réussi, False sinon
    """
    user = get_user_by_id(user_id)
    if not user:
        return False
    
    passwords = load_passwords()
    email = user.get('email', '').lower()
    fullname = user.get('fullname', '').lower()
    
    # Mettre à jour les mots de passe (seront hashés automatiquement)
    passwords[email] = new_password
    passwords[fullname] = new_password
    
    return save_passwords(passwords, hash_new_passwords=True)

