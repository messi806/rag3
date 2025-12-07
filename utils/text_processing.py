"""
Traitement et découpage de texte en chunks
"""
from typing import List, Dict


def chunk_text(text: str, chunk_size: int = 500, overlap: int = 50) -> List[Dict]:
    """
    Découpe un texte en chunks avec overlap
    
    Args:
        text: Texte à découper
        chunk_size: Taille maximale d'un chunk (en caractères)
        overlap: Nombre de caractères de chevauchement entre chunks
        
    Returns:
        Liste de dictionnaires contenant les chunks avec leur page
    """
    if not text:
        return []
    
    chunks = []
    start = 0
    page = 1  # Par défaut, on assigne la page 1
    
    while start < len(text):
        # Calculer la fin du chunk
        end = min(start + chunk_size, len(text))
        
        # Extraire le chunk
        chunk_text = text[start:end]
        
        # Essayer de couper à la fin d'une phrase si possible
        if end < len(text):
            # Chercher le dernier point, point d'exclamation ou point d'interrogation
            last_sentence_end = max(
                chunk_text.rfind('.'),
                chunk_text.rfind('!'),
                chunk_text.rfind('?')
            )
            
            # Si on trouve une fin de phrase dans les 100 derniers caractères, couper là
            if last_sentence_end > len(chunk_text) - 100 and last_sentence_end > 0:
                chunk_text = chunk_text[:last_sentence_end + 1]
                end = start + last_sentence_end + 1
        
        chunks.append({
            "text": chunk_text.strip(),
            "page": page,
            "start_char": start,
            "end_char": end
        })
        
        # Avancer avec overlap
        start = end - overlap
        if start < 0:
            start = end
    
    return chunks


