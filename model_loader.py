"""
Chargement des modèles d'embedding et création d'embeddings
"""
import streamlit as st
from sentence_transformers import SentenceTransformer
from typing import List, Dict
from config.settings import EMBEDDING_MODEL_NAME
from utils.text_processing import chunk_text

@st.cache_resource
def load_embedding_model():
    """
    Charge le modèle d'embedding (mis en cache par Streamlit)
    
    Returns:
        Modèle SentenceTransformer
    """
    model = SentenceTransformer(EMBEDDING_MODEL_NAME)
    return model

def create_embeddings_for_documents(extracted_texts: List[Dict], model: SentenceTransformer) -> Dict:
    """
    Crée les embeddings pour les nouveaux documents
    
    Args:
        extracted_texts: Liste de dictionnaires contenant les textes extraits
        model: Modèle SentenceTransformer
        
    Returns:
        Dictionnaire contenant les embeddings avec métadonnées
    """
    all_chunks = []
    
    for doc_idx, doc in enumerate(extracted_texts, 1):
        text = doc["text"]
        # Récupérer le numéro de page réel du document (si disponible)
        original_page = doc.get("page", 1)
        doc_chunks = chunk_text(text)
        
        for chunk_idx, chunk_data in enumerate(doc_chunks, 1):
            all_chunks.append({
                "chunk_id": len(all_chunks) + 1,
                "document_id": doc_idx,
                "document_filename": doc["filename"],
                "text": chunk_data["text"],
                "page": original_page,  # Utiliser le numéro de page réel du document
                "char_count": len(chunk_data["text"])
            })
    
    # Créer les embeddings pour tous les chunks
    texts = [chunk["text"] for chunk in all_chunks]
    embeddings = model.encode(texts, normalize_embeddings=True, convert_to_numpy=True)
    
    # Ajouter les embeddings aux chunks
    for i, chunk in enumerate(all_chunks):
        chunk["embedding"] = embeddings[i].tolist()
    
    return {
        "model_name": EMBEDDING_MODEL_NAME,
        "embedding_dimension": embeddings.shape[1],
        "total_embeddings": len(embeddings),
        "chunks_with_embeddings": all_chunks
    }







