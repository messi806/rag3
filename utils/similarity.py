"""
Fonctions de calcul de similarité
"""
import numpy as np


def cosine_similarity(vec1: np.ndarray, vec2: np.ndarray) -> float:
    """
    Calcule la similarité cosinus entre deux vecteurs
    
    Args:
        vec1: Premier vecteur
        vec2: Deuxième vecteur
        
    Returns:
        Score de similarité cosinus (entre -1 et 1)
    """
    # Normaliser les vecteurs
    vec1_norm = vec1 / (np.linalg.norm(vec1) + 1e-8)
    vec2_norm = vec2 / (np.linalg.norm(vec2) + 1e-8)
    
    # Calculer le produit scalaire
    return np.dot(vec1_norm, vec2_norm)


