"""
Module de gestion sécurisée des mots de passe
Utilise bcrypt pour hasher et vérifier les mots de passe
"""

import bcrypt
from typing import Optional


def hash_password(password: str) -> str:
    """
    Hash un mot de passe en utilisant bcrypt
    
    Args:
        password: Mot de passe en clair
        
    Returns:
        Hash du mot de passe (string)
    """
    # Générer un salt et hasher le mot de passe
    salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(password.encode('utf-8'), salt)
    return hashed.decode('utf-8')


def verify_password_hash(hashed_password: str, password: str) -> bool:
    """
    Vérifie si un mot de passe correspond au hash
    
    Args:
        hashed_password: Hash du mot de passe stocké
        password: Mot de passe en clair à vérifier
        
    Returns:
        True si le mot de passe correspond, False sinon
    """
    try:
        # Vérifier si le mot de passe correspond au hash
        return bcrypt.checkpw(
            password.encode('utf-8'),
            hashed_password.encode('utf-8')
        )
    except Exception:
        return False


def is_hashed(password: str) -> bool:
    """
    Vérifie si un mot de passe est déjà hashé
    Les hash bcrypt commencent généralement par $2b$ ou $2a$
    
    Args:
        password: Chaîne à vérifier
        
    Returns:
        True si c'est un hash, False sinon
    """
    return password.startswith('$2b$') or password.startswith('$2a$') or password.startswith('$2y$')



