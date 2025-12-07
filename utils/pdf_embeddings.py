"""
Création d'embeddings pour les pages spécifiques du PDF soi10005.pdf
"""
import os
import json
from typing import Dict, Optional
import streamlit as st
from model_loader import load_embedding_model, create_embeddings_for_documents
from utils.pdf_extractor import extract_pages_from_pdf
from config.settings import EMBEDDINGS_DIR


def create_pdf_embeddings(pdf_path: str, start_page: int, end_page: int, save_path: Optional[str] = None) -> Dict:
    """
    Crée les embeddings pour les pages spécifiées d'un PDF
    
    Args:
        pdf_path: Chemin vers le fichier PDF
        start_page: Première page à extraire (1-indexed)
        end_page: Dernière page à extraire (1-indexed)
        save_path: Chemin pour sauvegarder les embeddings (optionnel)
        
    Returns:
        Dictionnaire contenant les embeddings
    """
    # Charger le modèle d'embedding
    model = load_embedding_model()
    
    # Extraire les pages du PDF
    extracted_pages = extract_pages_from_pdf(pdf_path, start_page, end_page)
    
    if not extracted_pages:
        return {
            "model_name": None,
            "embedding_dimension": 0,
            "total_embeddings": 0,
            "chunks_with_embeddings": []
        }
    
    # Créer les embeddings
    embeddings_data = create_embeddings_for_documents(extracted_pages, model)
    
    # Sauvegarder si un chemin est fourni
    if save_path:
        os.makedirs(os.path.dirname(save_path), exist_ok=True)
        with open(save_path, 'w', encoding='utf-8') as f:
            json.dump(embeddings_data, f, indent=2, ensure_ascii=False)
    
    return embeddings_data


def load_pdf_embeddings(embeddings_path: str) -> Optional[Dict]:
    """
    Charge les embeddings depuis un fichier JSON
    
    Args:
        embeddings_path: Chemin vers le fichier JSON des embeddings
        
    Returns:
        Dictionnaire contenant les embeddings ou None si erreur
    """
    if not os.path.exists(embeddings_path):
        return None
    
    try:
        with open(embeddings_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception as e:
        print(f"Erreur lors du chargement des embeddings: {e}")
        return None

