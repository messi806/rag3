"""
Formatage des résultats pour le LLM et l'affichage
"""
from typing import List, Tuple, Dict

def format_context_for_llm(results: List[Tuple[float, Dict]]) -> str:
    """
    Formate les résultats de recherche comme contexte pour le LLM
    
    Args:
        results: Liste de tuples (similarity_score, chunk_dict)
        
    Returns:
        Chaîne formatée avec le contexte
    """
    context_parts = []
    for i, (similarity, chunk) in enumerate(results, 1):
        doc_name = chunk.get('document_filename', 'N/A')
        page = chunk.get('page', 'N/A')
        action_id = chunk.get('action_id', None)
        uploaded_by = chunk.get('uploaded_by', None)
        upload_date = chunk.get('upload_date', None)
        
        # Améliorer le formatage pour inclure plus d'infos
        metadata_parts = [f"Document {i}", f"Fichier: {doc_name}"]
        
        if action_id:
            metadata_parts.append(f"Action ID: {action_id}")
        
        if uploaded_by:
            metadata_parts.append(f"Uploadé par: {uploaded_by}")
        
        if upload_date:
            metadata_parts.append(f"Date: {upload_date}")
        
        if page != 'N/A' and page != 0:
            metadata_parts.append(f"Page: {page}")
        
        metadata = " - ".join(metadata_parts)
        context_parts.append(f"[{metadata}]\n{chunk['text']}\n")
    
    return "\n".join(context_parts)

def format_sources_for_display(results: List[Tuple[float, Dict]]) -> List[Dict]:
    """
    Formate les sources pour l'affichage dans l'interface
    
    Args:
        results: Liste de tuples (similarity_score, chunk_dict)
        
    Returns:
        Liste de dictionnaires avec les informations des sources
    """
    sources = []
    for similarity, chunk in results:
        source_info = {
            "document": chunk.get('document_filename', 'N/A'),
            "page": chunk.get('page', 'N/A'),
            "similarity": f"{similarity:.4f}"
        }
        
        # Ajouter les informations sur qui a uploadé
        if chunk.get('uploaded_by'):
            source_info["uploaded_by"] = chunk.get('uploaded_by')
        
        if chunk.get('upload_date'):
            source_info["upload_date"] = chunk.get('upload_date')
        
        if chunk.get('action_id'):
            source_info["action_id"] = chunk.get('action_id')
        
        sources.append(source_info)
    return sources




