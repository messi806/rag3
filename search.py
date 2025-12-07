"""
Recherche de chunks similaires avec filtres
"""
import numpy as np
from sentence_transformers import SentenceTransformer
from typing import List, Dict, Optional, Tuple
from utils.similarity import cosine_similarity
from config.settings import N_RESULTS

def search_similar_chunks(
    question: str,
    model: SentenceTransformer,
    embeddings_data: Dict,
    n_results: int = N_RESULTS,
    filter_documents: Optional[List[str]] = None,
    filter_pages: Optional[Tuple[int, int]] = None,
    filter_keywords: Optional[List[str]] = None,
    additional_kb_data: Optional[List[Dict]] = None
) -> List[Tuple[float, Dict]]:
    """
    Recherche les chunks les plus similaires avec filtres optionnels
    Peut rechercher dans plusieurs bases de connaissances
    
    Args:
        question: Question de l'utilisateur
        model: Modèle SentenceTransformer
        embeddings_data: Données contenant les chunks avec embeddings (base principale)
        n_results: Nombre de résultats à retourner
        filter_documents: Liste de noms de documents à filtrer
        filter_pages: Tuple (start_page, end_page) pour filtrer par pages
        filter_keywords: Liste de mots-clés à rechercher dans le texte
        additional_kb_data: Liste de dictionnaires d'embeddings supplémentaires (utilisateurs, entreprises)
        
    Returns:
        Liste de tuples (similarity_score, chunk_dict) triés par similarité décroissante
    """
    # Créer l'embedding de la question
    question_embedding = model.encode(question, normalize_embeddings=True, convert_to_numpy=True)
    
    # Récupérer les chunks de la base principale
    chunks = embeddings_data.get('chunks_with_embeddings', []) if embeddings_data else []
    
    # Ajouter les chunks des bases supplémentaires (utilisateurs et entreprises)
    if additional_kb_data:
        for kb_data in additional_kb_data:
            if kb_data and kb_data.get('chunks_with_embeddings'):
                chunks.extend(kb_data['chunks_with_embeddings'])
    
    # Appliquer les filtres
    filtered_chunks = chunks
    
    # Filtre par nom de document
    if filter_documents and len(filter_documents) > 0:
        filtered_chunks = [
            chunk for chunk in filtered_chunks
            if chunk.get('document_filename', '') in filter_documents
        ]
    
    # Filtre par plage de pages
    if filter_pages and len(filter_pages) == 2:
        start_page, end_page = filter_pages
        filtered_chunks = [
            chunk for chunk in filtered_chunks
            if start_page <= chunk.get('page', 0) <= end_page
        ]
    
    # Filtre par mots-clés dans le texte
    if filter_keywords and len(filter_keywords) > 0:
        keywords_lower = [kw.lower() for kw in filter_keywords]
        filtered_chunks = [
            chunk for chunk in filtered_chunks
            if any(kw in chunk.get('text', '').lower() for kw in keywords_lower)
        ]
    
    if not filtered_chunks:
        return []
    
    # Calculer les similarités
    similarities = []
    for chunk in filtered_chunks:
        chunk_embedding = np.array(chunk['embedding'])
        similarity = cosine_similarity(question_embedding, chunk_embedding)
        
        # Bonus de priorité pour les fichiers d'actions réelles (CONTENU des fichiers)
        # Si le chunk provient d'un fichier d'action réel (contient ".xlsx" ou ".pdf" dans le nom)
        document_filename = chunk.get('document_filename', '').lower()
        
        # PRIORITÉ MAXIMALE : Contenu réel des fichiers (avec extension .xlsx, .pdf)
        if ('.xlsx' in document_filename or '.pdf' in document_filename or 
            document_filename.endswith('.xlsx') or document_filename.endswith('.pdf')):
            # Augmenter TRÈS significativement la similarité pour prioriser le CONTENU des fichiers
            similarity = min(1.0, similarity * 1.8)  # Bonus très élevé pour le contenu réel
        
        # Bonus moyen pour les fichiers d'actions (sans extension mais avec "action" dans le nom)
        elif ('action' in document_filename and 
              'actions de sensibilisation' not in document_filename and
              'liste complète' not in document_filename):
            # Augmenter la similarité pour les fichiers d'actions
            similarity = min(1.0, similarity * 1.3)
        
        # Bonus plus faible pour les métadonnées de la base de données (statistiques, liste)
        elif 'actions de sensibilisation' in document_filename.lower() or 'liste complète' in document_filename.lower():
            # Bonus modéré pour les métadonnées (moins prioritaire que le contenu réel)
            similarity = min(1.0, similarity * 1.2)
        
        similarities.append((similarity, chunk))
    
    # Trier par similarité décroissante
    similarities.sort(key=lambda x: x[0], reverse=True)
    
    # Si la question contient des mots-clés sur les actions, forcer l'inclusion des chunks
    question_lower = question.lower()
    action_keywords = ['dernière', 'dernier', 'dernières', 'derniers', 'récente', 'récent', 
                       'action', 'actions', 'sensibilisation', 'sensibilisations', 'fichier', 'fichiers',
                       'donne', 'donne-moi', 'donne moi', 'quelle', 'quelles', 'quel', 'quels',
                       'analyse', 'analyser', 'contenu', 'détails']
    is_action_question = any(keyword in question_lower for keyword in action_keywords)
    
    # Détecter si on mentionne un fichier spécifique dans la question
    import re
    file_mentions = []
    # Chercher des noms de fichiers mentionnés (ex: "action_fevrier.xlsx", "action 6", "ID 6")
    file_patterns = [
        r'action[_\s]*(\d+)',  # "action 6", "action_6"
        r'id[_\s]*(\d+)',      # "ID 6", "id 6"
        r'([a-z0-9_]+\.(xlsx|pdf))',  # "action_fevrier.xlsx"
    ]
    for pattern in file_patterns:
        matches = re.findall(pattern, question_lower)
        if matches:
            file_mentions.extend(matches)
    
    # Chercher les chunks de fichiers réels (avec extension .xlsx ou .pdf) dans tous les chunks disponibles
    file_content_chunks = [(sim, chunk) for sim, chunk in similarities 
                          if ('.xlsx' in chunk.get('document_filename', '').lower() or 
                              '.pdf' in chunk.get('document_filename', '').lower() or
                              chunk.get('document_filename', '').lower().endswith('.xlsx') or
                              chunk.get('document_filename', '').lower().endswith('.pdf'))]
    
    # Si on mentionne un fichier spécifique, chercher ses chunks
    if file_mentions:
        for mention in file_mentions:
            mention_str = str(mention[0]) if isinstance(mention, tuple) else str(mention)
            # Chercher tous les chunks de ce fichier spécifique
            specific_file_chunks = []
            for chunk in filtered_chunks:
                doc_name = chunk.get('document_filename', '').lower()
                action_id = chunk.get('action_id')
                
                # Vérifier si c'est le bon fichier/action
                if (mention_str in doc_name or 
                    mention_str in str(action_id).lower() or
                    (mention_str.isdigit() and action_id and int(mention_str) == action_id)):
                    # Vérifier que c'est un fichier réel (avec extension)
                    if ('.xlsx' in doc_name or '.pdf' in doc_name or
                        doc_name.endswith('.xlsx') or doc_name.endswith('.pdf')):
                        specific_file_chunks.append((0.95, chunk))
            
            if specific_file_chunks:
                # Retourner TOUS les chunks de ce fichier avec haute priorité
                # Ne pas limiter pour avoir tout le contenu
                return specific_file_chunks
    
    # Chercher les chunks de la base de données des actions (métadonnées)
    db_chunks = [(sim, chunk) for sim, chunk in similarities 
                if 'actions de sensibilisation' in chunk.get('document_filename', '').lower() 
                or 'liste complète' in chunk.get('document_filename', '').lower()]
    
    if is_action_question:
        # PRIORITÉ 1 : Contenu réel des fichiers (avec extension)
        if file_content_chunks:
            # Forcer une haute priorité pour le contenu des fichiers
            forced_file_results = []
            for sim, chunk in file_content_chunks:
                forced_file_results.append((max(0.9, sim), chunk))  # Très haute priorité
            
            # Grouper par fichier pour pouvoir retourner TOUS les chunks d'un fichier spécifique
            chunks_by_file = {}
            for sim, chunk in file_content_chunks:
                doc_name = chunk.get('document_filename', '')
                action_id = chunk.get('action_id')
                file_key = f"{doc_name}_{action_id}"
                
                if file_key not in chunks_by_file:
                    chunks_by_file[file_key] = []
                chunks_by_file[file_key].append((sim, chunk))
            
            # Si on a un seul fichier avec beaucoup de chunks, retourner TOUS ses chunks
            if len(chunks_by_file) == 1:
                single_file_chunks = list(chunks_by_file.values())[0]
                # Retourner TOUS les chunks de ce fichier (pas de limite)
                return [(max(0.9, sim), chunk) for sim, chunk in single_file_chunks]
            
            # Sinon, combiner avec les métadonnées
            other_results = [(sim, chunk) for sim, chunk in similarities 
                           if chunk not in [c for _, c in file_content_chunks]]
            
            # Combiner : contenu de fichiers d'abord, puis autres
            all_results = forced_file_results + other_results
            all_results.sort(key=lambda x: x[0], reverse=True)
            return all_results[:n_results]
        
        # PRIORITÉ 2 : Métadonnées de la base de données
        elif db_chunks:
            # On a des chunks de la base de données, les forcer en priorité
            forced_results = []
            for sim, chunk in db_chunks:
                # Forcer une similarité minimale de 0.7 pour les questions sur les actions
                forced_results.append((max(0.7, sim), chunk))
            
            # Ajouter les autres résultats après
            other_results = [(sim, chunk) for sim, chunk in similarities 
                           if chunk not in [c for _, c in db_chunks]]
            
            # Combiner et trier
            all_results = forced_results + other_results
            all_results.sort(key=lambda x: x[0], reverse=True)
            return all_results[:n_results]
        
        # PRIORITÉ 3 : Si pas de résultats, chercher dans tous les chunks filtrés
        elif not similarities or (similarities and similarities[0][0] < 0.3):
            # Chercher les chunks de fichiers réels dans tous les chunks filtrés
            file_chunks_in_filtered = [(0.85, chunk) for chunk in filtered_chunks 
                                      if ('.xlsx' in chunk.get('document_filename', '').lower() or 
                                          '.pdf' in chunk.get('document_filename', '').lower())]
            
            if file_chunks_in_filtered:
                # Retourner au moins ces chunks de contenu
                return file_chunks_in_filtered[:n_results]
            
            # Sinon chercher les métadonnées
            db_chunks_in_filtered = [(0.8, chunk) for chunk in filtered_chunks 
                                    if 'actions de sensibilisation' in chunk.get('document_filename', '').lower() 
                                    or 'liste complète' in chunk.get('document_filename', '').lower()]
            
            if db_chunks_in_filtered:
                # Retourner au moins ces chunks
                return db_chunks_in_filtered[:n_results]
    
    return similarities[:n_results]




