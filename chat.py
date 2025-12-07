"""
Composants du chat
"""
import streamlit as st
from typing import List, Dict
from config.settings import WELCOME_MESSAGE
from config.knowledge_bases import get_kb_file_path
from embeddings.manager import load_embeddings_from_file
from embeddings.model_loader import load_embedding_model
from rag.search import search_similar_chunks
from rag.generator import generate_response_ollama
from rag.formatters import format_context_for_llm, format_sources_for_display
from utils.email_intent_detector import detect_email_intent
from ui.components.email_sensibilisation import render_email_composer
from utils.action_query_detector import detect_action_query

def initialize_chat_history():
    """Initialise l'historique du chat avec le message de bienvenue (comme app_streamlit.py)"""
    if 'chat_history' not in st.session_state:
        st.session_state.chat_history = []
    
    # Message de bienvenue de M2G (seulement si l'historique est vide)
    if not st.session_state.chat_history:
        welcome_message = WELCOME_MESSAGE
        st.session_state.chat_history.append({
            "role": "assistant",
            "content": welcome_message
        })

def render_chat_interface(current_kb_data: dict, kb_id: str, chatbot_icon):
    """
    Affiche l'interface de chat complète avec un design moderne
    
    Args:
        current_kb_data: Données de la base de connaissances actuelle
        kb_id: ID de la base de connaissances
        chatbot_icon: Icône du chatbot (PIL Image ou None)
    """
    # Header moderne avec gradient
    st.markdown(
        f"""
        <div style='text-align: center; padding: 1.5rem 0; margin-bottom: 2rem;'>
            <h1 style='background: linear-gradient(135deg, #2563eb 0%, #7c3aed 100%);
                       -webkit-background-clip: text;
                       -webkit-text-fill-color: transparent;
                       background-clip: text;
                       font-size: 2rem;
                       font-weight: 700;
                       margin: 0 0 0.5rem 0;'>
                💬 Chat avec M2G
            </h1>
            <p style='color: #1a1a1a; font-size: 1rem; margin: 0;'>
                Base de connaissances: <strong style='color: #2563eb;'>{current_kb_data['name']}</strong>
            </p>
        </div>
        """,
        unsafe_allow_html=True
    )
    
    # Charger les embeddings existants au démarrage si disponibles
    if not current_kb_data['embeddings_data']:
        kb_file = get_kb_file_path(kb_id)
        embeddings_data = load_embeddings_from_file(kb_file)
        if embeddings_data:
            current_kb_data['embeddings_data'] = embeddings_data
    
    # Charger le modèle d'embedding
    if st.session_state.embedding_model is None:
        with st.spinner("⏳ Chargement du modèle d'embedding..."):
            st.session_state.embedding_model = load_embedding_model()
    
    # Initialiser l'historique
    initialize_chat_history()
    
    # Container pour les messages avec style
    st.markdown(
        """
        <style>
        .chat-container {
            max-height: 600px;
            overflow-y: auto;
            padding: 1rem;
        }
        </style>
        """,
        unsafe_allow_html=True
    )
    
    # Afficher l'historique du chat (comme app_streamlit.py)
    for message in st.session_state.chat_history:
        # Utiliser l'icône personnalisée pour les messages de l'assistant
        avatar = chatbot_icon if message["role"] == "assistant" and chatbot_icon else None
        with st.chat_message(message["role"], avatar=avatar):
            st.markdown(message["content"])
            if "sources" in message:
                with st.expander("📎 Sources utilisées"):
                    for source in message["sources"]:
                        st.text(f"Document: {source['document']}")
                        st.text(f"Page: {source.get('page', 'N/A')}")
    
    # Zone de saisie (comme app_streamlit.py)
    if prompt := st.chat_input("Posez votre question..."):
        handle_user_query(
            prompt,
            current_kb_data,
            kb_id,
            chatbot_icon
        )
    
    # Afficher le composant d'email si nécessaire (après la zone de saisie)
    if kb_id == 'sensibilisation':
        # Vérifier si on doit afficher le composant d'email
        if st.session_state.get('show_email_composer', False):
            render_email_composer(
                st.session_state.get('email_user_message', ''),
                kb_id,
                chatbot_icon
            )
        elif 'draft_email' in st.session_state:
            # Afficher le composant si un brouillon existe
            render_email_composer(
                st.session_state['draft_email'].get('original_message', ''),
                kb_id,
                chatbot_icon
            )
    
    # Bouton pour effacer l'historique
    if len(st.session_state.chat_history) > 1:  # Plus que le message de bienvenue
        col1, col2, col3 = st.columns([1, 1, 1])
        with col2:
            if st.button("🗑️ Effacer l'historique", use_container_width=True):
                st.session_state.chat_history = []
                st.rerun()

def handle_user_query(prompt: str, current_kb_data: dict, kb_id: str, chatbot_icon):
    """
    Gère une question de l'utilisateur avec accès aux bases utilisateurs et entreprises
    
    Args:
        prompt: Question de l'utilisateur
        current_kb_data: Données de la base de connaissances principale
        kb_id: ID de la base de connaissances actuelle
        chatbot_icon: Icône du chatbot
    """
    # Détecter l'intention d'envoyer un email (uniquement pour Sensibilisation)
    if kb_id == 'sensibilisation':
        is_email_intent, target_user = detect_email_intent(prompt)
        
        # Debug: afficher dans la console (optionnel, peut être retiré après)
        if is_email_intent:
            print(f"[DEBUG] Intention email détectée pour: {prompt}")
        
        if is_email_intent:
            # Afficher le message de confirmation
            with st.chat_message("assistant", avatar=chatbot_icon):
                st.markdown("📧 Je comprends que vous souhaitez envoyer un email de sensibilisation. Laissez-moi vous aider à le rédiger.")
            
            # Ajouter à l'historique
            st.session_state.chat_history.append({
                "role": "assistant",
                "content": "📧 Je comprends que vous souhaitez envoyer un email de sensibilisation. Laissez-moi vous aider à le rédiger."
            })
            
            # Marquer qu'on doit afficher le composant d'email
            st.session_state['show_email_composer'] = True
            st.session_state['email_user_message'] = prompt
            
            # Ne pas afficher ici, sera affiché dans le rendu principal
            return  # Ne pas continuer avec la recherche RAG normale
    
    # Vérifier que des documents sont chargés (comme app_streamlit.py)
    if not current_kb_data['embeddings_data']:
        st.warning("⚠ Veuillez d'abord charger des documents dans la sidebar")
    else:
        # Ajouter la question à l'historique
        st.session_state.chat_history.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)
        
        # Recherche RAG avec accès aux bases utilisateurs et entreprises
        with st.chat_message("assistant", avatar=chatbot_icon):
            with st.spinner("Recherche en cours..."):
                # Charger les bases supplémentaires (utilisateurs et entreprises) si disponibles
                additional_kb_data = []
                if 'knowledge_bases' in st.session_state:
                    # Charger la base utilisateurs depuis la base de données SQLite
                    try:
                        from database.db_manager import get_db_manager
                        db = get_db_manager()
                        users_text = db.get_utilisateurs_as_text()
                        
                        if users_text and "Aucun utilisateur" not in users_text:
                            # Créer un embedding pour les utilisateurs depuis la base de données
                            # On crée un chunk temporaire avec le texte des utilisateurs
                            users_embedding = st.session_state.embedding_model.encode(
                                users_text, 
                                normalize_embeddings=True, 
                                convert_to_numpy=True
                            )
                            
                            # Créer une structure compatible avec les embeddings
                            users_kb_data = {
                                'chunks_with_embeddings': [{
                                    'chunk_id': 0,
                                    'document_filename': 'Base de données - Utilisateurs',
                                    'text': users_text,
                                    'page': 0,
                                    'embedding': users_embedding.tolist()
                                }]
                            }
                            additional_kb_data.append(users_kb_data)
                    except Exception as e:
                        pass  # Si la base de données n'existe pas encore, on continue
                    
                    # Charger la base entreprises (fichier JSON)
                    if 'entreprises' in st.session_state.knowledge_bases:
                        entreprises_kb = st.session_state.knowledge_bases['entreprises']
                        if not entreprises_kb.get('embeddings_data'):
                            entreprises_file = get_kb_file_path('entreprises')
                            entreprises_data = load_embeddings_from_file(entreprises_file)
                            if entreprises_data:
                                entreprises_kb['embeddings_data'] = entreprises_data
                        if entreprises_kb.get('embeddings_data'):
                            additional_kb_data.append(entreprises_kb['embeddings_data'])
                    
                    # Charger les embeddings des actions de sensibilisation si on est sur la page sensibilisation
                    if kb_id == 'sensibilisation':
                        try:
                            from config.settings import EMBEDDINGS_ACTIONS_FILE
                            
                            # Détecter si la question porte sur les actions réelles
                            is_action_query, query_user_name = detect_action_query(prompt)
                            
                            # TOUJOURS charger les embeddings des fichiers d'actions uploadés (contenu réel)
                            actions_data = load_embeddings_from_file(EMBEDDINGS_ACTIONS_FILE)
                            if actions_data and actions_data.get('chunks_with_embeddings'):
                                num_chunks = len(actions_data.get('chunks_with_embeddings', []))
                                # Afficher les fichiers trouvés
                                fichiers_trouves = set()
                                fichiers_avec_contenu = set()
                                chunks_par_fichier = {}
                                
                                for chunk in actions_data.get('chunks_with_embeddings', []):
                                    doc_name = chunk.get('document_filename', '')
                                    action_id = chunk.get('action_id')
                                    
                                    if doc_name:
                                        fichiers_trouves.add(doc_name)
                                        # Vérifier si c'est un fichier réel (avec extension) ou juste des métadonnées
                                        if '.xlsx' in doc_name.lower() or '.pdf' in doc_name.lower():
                                            fichiers_avec_contenu.add(doc_name)
                                            # Compter les chunks par fichier
                                            if doc_name not in chunks_par_fichier:
                                                chunks_par_fichier[doc_name] = {'count': 0, 'action_id': action_id}
                                            chunks_par_fichier[doc_name]['count'] += 1
                                
                                st.info(f"📊 {num_chunks} chunks d'actions chargés depuis {EMBEDDINGS_ACTIONS_FILE}")
                                
                                # Afficher le détail par fichier
                                if chunks_par_fichier:
                                    for file_name, info in chunks_par_fichier.items():
                                        st.info(f"   📄 {file_name} (ID: {info['action_id']}) : {info['count']} chunk(s) de contenu réel")
                                
                                if not fichiers_avec_contenu:
                                    st.warning("⚠️ Aucun fichier avec contenu réel trouvé (seulement des métadonnées)")
                                
                                # TOUJOURS mettre les fichiers d'actions en PRIORITÉ ABSOLUE (contenu réel)
                                # Car le contenu des fichiers est plus important que les métadonnées
                                additional_kb_data.insert(0, actions_data)
                            else:
                                st.warning(f"⚠️ Aucun embedding d'actions trouvé dans {EMBEDDINGS_ACTIONS_FILE}")
                            
                            # TOUJOURS charger les métadonnées des actions (statistiques et liste)
                            # Même si la détection échoue, charger les données pour être sûr
                            if is_action_query and query_user_name:
                                # Si question sur un utilisateur spécifique, charger ses actions
                                actions_text = db.get_actions_by_user_for_rag(query_user_name)
                            else:
                                # Sinon, charger toutes les actions (TOUJOURS pour sensibilisation)
                                actions_text = db.get_all_actions_for_rag()
                            
                            if actions_text and "Aucune action" not in actions_text:
                                # Debug: afficher un aperçu
                                st.info(f"📋 Données de la base de données chargées ({len(actions_text)} caractères)")
                                
                                actions_embedding = st.session_state.embedding_model.encode(
                                    actions_text,
                                    normalize_embeddings=True,
                                    convert_to_numpy=True
                                )
                                actions_metadata_kb = {
                                    'chunks_with_embeddings': [{
                                        'chunk_id': -1,
                                        'document_filename': 'Actions de Sensibilisation - Liste Complète' if not (is_action_query and query_user_name) else f'Actions de {query_user_name}',
                                        'text': actions_text,
                                        'page': 0,
                                        'embedding': actions_embedding.tolist()
                                    }]
                                }
                                # TOUJOURS mettre en priorité pour les questions sur les actions
                                additional_kb_data.insert(0, actions_metadata_kb)
                            else:
                                st.warning("⚠️ Aucune action trouvée dans la base de données")
                        except Exception as e:
                            # Même en cas d'erreur, essayer de charger les métadonnées des actions
                            try:
                                is_action_query, query_user_name = detect_action_query(prompt)
                                if is_action_query and query_user_name:
                                    actions_text = db.get_actions_by_user_for_rag(query_user_name)
                                else:
                                    actions_text = db.get_all_actions_for_rag()
                                
                                if actions_text and "Aucune action" not in actions_text:
                                    actions_embedding = st.session_state.embedding_model.encode(
                                        actions_text,
                                        normalize_embeddings=True,
                                        convert_to_numpy=True
                                    )
                                    actions_metadata_kb = {
                                        'chunks_with_embeddings': [{
                                            'chunk_id': -1,
                                            'document_filename': 'Actions de Sensibilisation - Liste Complète',
                                            'text': actions_text,
                                            'page': 0,
                                            'embedding': actions_embedding.tolist()
                                        }]
                                    }
                                    if is_action_query:
                                        additional_kb_data.insert(0, actions_metadata_kb)
                                    else:
                                        additional_kb_data.append(actions_metadata_kb)
                            except:
                                pass
                
                # Vérifier si les embeddings sont chargés
                if not current_kb_data.get('embeddings_data'):
                    st.warning("⚠️ DEBUG: embeddings_data est vide ou None")
                    # Essayer de charger depuis le fichier
                    kb_file = get_kb_file_path(kb_id)
                    embeddings_data = load_embeddings_from_file(kb_file)
                    if embeddings_data:
                        current_kb_data['embeddings_data'] = embeddings_data
                        st.info(f"✅ DEBUG: Embeddings chargés depuis {kb_file}: {len(embeddings_data.get('chunks_with_embeddings', []))} chunks")
                    else:
                        st.error(f"❌ DEBUG: Impossible de charger les embeddings depuis {kb_file}")
                
                results = search_similar_chunks(
                    prompt,
                    st.session_state.embedding_model,
                    current_kb_data['embeddings_data'] if current_kb_data.get('embeddings_data') else {},
                    n_results=3,
                    filter_documents=current_kb_data['filter_documents'],
                    filter_pages=None,  # Désactiver le filtre de pages pour permettre la recherche dans tous les chunks
                    filter_keywords=current_kb_data['filter_keywords'],
                    additional_kb_data=additional_kb_data if additional_kb_data else None
                )
                
                # Debug: Afficher les résultats de la recherche
                if results:
                    st.info(f"🔍 DEBUG: {len(results)} résultat(s) trouvé(s) par la recherche sémantique (meilleure similarité: {results[0][0]:.4f})")
                else:
                    st.warning("⚠️ DEBUG: Aucun résultat trouvé par la recherche sémantique")
                
                # Fallback FORT : Si aucune résultat trouvé ou similarité très faible, forcer l'inclusion des données d'actions
                if kb_id == 'sensibilisation':
                    # Si pas de résultats ou similarité très faible, forcer l'inclusion
                    if not results or (results and len(results) > 0 and results[0][0] < 0.3):
                        # Charger les métadonnées des actions depuis additional_kb_data
                        if additional_kb_data:
                            for kb_data in additional_kb_data:
                                if kb_data and kb_data.get('chunks_with_embeddings'):
                                    for chunk in kb_data['chunks_with_embeddings']:
                                        doc_name = chunk.get('document_filename', '')
                                        # Chercher les métadonnées (statistiques, liste complète)
                                        if ('Actions de Sensibilisation' in doc_name or 
                                            'liste complète' in doc_name.lower() or 
                                            'STATISTIQUES' in doc_name.upper() or
                                            'Actions de' in doc_name):
                                            if not results:
                                                results = [(0.9, chunk)]
                                            else:
                                                # Ajouter en priorité
                                                results.insert(0, (0.9, chunk))
                                            break
                                    if results:
                                        break
                        
                        # Si toujours rien, charger directement depuis la base de données
                        if not results:
                            try:
                                actions_text = db.get_all_actions_for_rag()
                                if actions_text and "Aucune action" not in actions_text:
                                    # Créer un embedding à la volée
                                    actions_embedding = st.session_state.embedding_model.encode(
                                        actions_text,
                                        normalize_embeddings=True,
                                        convert_to_numpy=True
                                    )
                                    # Créer un chunk artificiel avec très haute similarité
                                    results = [(0.9, {
                                        'chunk_id': -1,
                                        'document_filename': 'Actions de Sensibilisation - Liste Complète',
                                        'text': actions_text,
                                        'page': 0,
                                        'embedding': actions_embedding.tolist()
                                    })]
                            except Exception as e:
                                st.warning(f"⚠️ Erreur lors du chargement des actions: {e}")
                
                # Fallback FORT : Pour les questions spécifiques sur les actions, chercher le contenu réel
                if kb_id == 'sensibilisation':
                    from utils.action_query_detector import detect_action_query
                    import re
                    is_action_query, _ = detect_action_query(prompt)
                    
                    # Détecter si la question demande d'analyser une action spécifique
                    prompt_lower = prompt.lower()
                    is_analyze_request = any(word in prompt_lower for word in ['analyse', 'analyser', 'analyser cette', 'analyser l\'action', 'contenu', 'détails', 'cible', 'objectif', 'donne'])
                    
                    # Détecter si on mentionne une action spécifique (ID, numéro, nom de fichier)
                    action_id_mentioned = None
                    file_name_mentioned = None
                    
                    # Chercher "action 6", "ID 6", "action #6", "l'action 6", "cette action", etc.
                    id_match = re.search(r'(?:action|id|#)\s*(\d+)', prompt_lower)
                    if id_match:
                        action_id_mentioned = int(id_match.group(1))
                    
                    # Chercher un nom de fichier mentionné dans la question
                    file_name_match = re.search(r'([a-z0-9_]+\.(xlsx|pdf))', prompt_lower)
                    if file_name_match:
                        file_name_mentioned = file_name_match.group(1)
                    
                    # Si pas d'ID ou nom explicite, chercher dans le contexte de la conversation
                    # (historique du chat pour trouver quelle action a été mentionnée précédemment)
                    if not action_id_mentioned and not file_name_mentioned:
                        # Chercher dans l'historique du chat pour trouver une action mentionnée
                        if 'chat_history' in st.session_state:
                            for msg in reversed(st.session_state.chat_history[-5:]):  # Derniers 5 messages
                                if msg.get('role') == 'assistant':
                                    content = msg.get('content', '').lower()
                                    # Chercher "action #X" ou "ID X" dans les réponses précédentes
                                    hist_id_match = re.search(r'(?:action|id)\s*#?\s*(\d+)', content)
                                    if hist_id_match:
                                        action_id_mentioned = int(hist_id_match.group(1))
                                        break
                                    # Chercher un nom de fichier dans les réponses précédentes
                                    hist_file_match = re.search(r'([a-z0-9_]+\.(xlsx|pdf))', content)
                                    if hist_file_match:
                                        file_name_mentioned = hist_file_match.group(1)
                                        break
                    
                    # Si toujours rien, chercher dans les résultats actuels pour trouver l'action la plus récente
                    if not action_id_mentioned and not file_name_mentioned and results:
                        for _, chunk in results:
                            doc_name = chunk.get('document_filename', '')
                            chunk_action_id = chunk.get('action_id')
                            
                            # Si c'est un fichier réel, utiliser son action_id
                            if ('.xlsx' in doc_name.lower() or '.pdf' in doc_name.lower()) and chunk_action_id:
                                action_id_mentioned = chunk_action_id
                                file_name_mentioned = doc_name
                                break
                            # Sinon, si c'est une métadonnée, extraire l'ID de l'action mentionnée
                            elif 'action #' in doc_name.lower() or 'id' in doc_name.lower():
                                # Essayer d'extraire l'ID depuis le texte du chunk
                                chunk_text = chunk.get('text', '')
                                text_id_match = re.search(r'action\s*#?\s*(\d+)', chunk_text.lower())
                                if text_id_match:
                                    action_id_mentioned = int(text_id_match.group(1))
                                    break
                    
                    # Si toujours rien mais qu'on a des métadonnées, prendre la dernière action
                    if not action_id_mentioned and not file_name_mentioned:
                        try:
                            # Récupérer la dernière action de la base de données
                            all_actions = db.get_all_actions_sensibilisation()
                            if all_actions:
                                # Trier par date décroissante et prendre la plus récente
                                sorted_actions = sorted(all_actions, key=lambda x: x.get('date_creation', ''), reverse=True)
                                if sorted_actions:
                                    last_action = sorted_actions[0]
                                    action_id_mentioned = last_action.get('id')
                                    file_name_mentioned = last_action.get('nom_fichier')
                        except:
                            pass
                    
                    # Vérifier si on a des résultats avec une bonne similarité
                    has_good_results = results and len(results) > 0 and results[0][0] > 0.3
                    
                    # TOUJOURS chercher le contenu réel si on a identifié une action ou si c'est une question sur les actions
                    # Même si la recherche sémantique n'a rien trouvé
                    should_search_content = (
                        is_analyze_request or 
                        is_action_query or 
                        'dernière' in prompt_lower or 
                        'dernier' in prompt_lower or 
                        'action' in prompt_lower or
                        action_id_mentioned is not None or
                        file_name_mentioned is not None
                    )
                    
                    # Si c'est une demande d'analyse ou une question sur les actions
                    if should_search_content:
                        
                        # PRIORITÉ 1 : Chercher TOUS les chunks du contenu réel des fichiers
                        # Si une action spécifique est mentionnée, chercher TOUS ses chunks
                        file_content_chunks = []
                        
                        # Debug : Afficher ce qu'on cherche
                        if action_id_mentioned or file_name_mentioned:
                            st.info(f"🔍 DEBUG: Recherche du contenu réel pour action_id={action_id_mentioned}, file_name={file_name_mentioned}")
                        
                        if additional_kb_data:
                            # Debug : Compter les chunks disponibles
                            total_chunks_available = sum(len(kb_data.get('chunks_with_embeddings', [])) for kb_data in additional_kb_data if kb_data)
                            st.info(f"🔍 DEBUG: {total_chunks_available} chunks disponibles dans additional_kb_data")
                            for kb_data in additional_kb_data:
                                if kb_data and kb_data.get('chunks_with_embeddings'):
                                    for chunk in kb_data['chunks_with_embeddings']:
                                        doc_name = chunk.get('document_filename', '')
                                        chunk_action_id = chunk.get('action_id')
                                        
                                        # Si c'est un fichier réel avec extension (.xlsx, .pdf)
                                        is_real_file = ('.xlsx' in doc_name.lower() or '.pdf' in doc_name.lower() or 
                                                       doc_name.lower().endswith('.xlsx') or doc_name.lower().endswith('.pdf'))
                                        
                                        # Si une action spécifique est mentionnée, ne prendre que ses chunks
                                        if action_id_mentioned:
                                            if chunk_action_id == action_id_mentioned and is_real_file:
                                                file_content_chunks.append((0.98, chunk))  # Très haute priorité
                                        # Sinon, prendre tous les fichiers réels
                                        elif is_real_file:
                                            # Si un nom de fichier est mentionné, prioriser ce fichier
                                            if file_name_mentioned and file_name_mentioned.lower() in doc_name.lower():
                                                file_content_chunks.append((0.98, chunk))
                                            else:
                                                file_content_chunks.append((0.95, chunk))
                            
                            # Debug : Afficher ce qu'on a trouvé
                            if file_content_chunks:
                                st.info(f"🔍 DEBUG: {len(file_content_chunks)} chunks de contenu réel trouvés")
                            else:
                                st.warning(f"🔍 DEBUG: Aucun chunk de contenu réel trouvé dans additional_kb_data")
                        
                        # Si on a trouvé du contenu de fichier, l'utiliser en priorité
                        if file_content_chunks:
                            # Trier par similarité décroissante
                            file_content_chunks.sort(key=lambda x: x[0], reverse=True)
                            
                            # Si une action spécifique est identifiée, prendre TOUS ses chunks
                            if action_id_mentioned or file_name_mentioned:
                                # Filtrer pour ne garder que les chunks de cette action spécifique
                                specific_chunks = []
                                for sim, chunk in file_content_chunks:
                                    chunk_action_id = chunk.get('action_id')
                                    chunk_file_name = chunk.get('document_filename', '')
                                    
                                    # Vérifier si c'est le bon fichier/action
                                    if action_id_mentioned:
                                        if chunk_action_id == action_id_mentioned:
                                            specific_chunks.append((0.98, chunk))
                                    elif file_name_mentioned:
                                        if file_name_mentioned.lower() in chunk_file_name.lower():
                                            specific_chunks.append((0.98, chunk))
                                
                                if specific_chunks:
                                    # Prendre TOUS les chunks de cette action
                                    results = specific_chunks
                                    st.success(f"✅ Contenu réel trouvé : {len(specific_chunks)} chunk(s) de l'action {action_id_mentioned or file_name_mentioned}")
                                else:
                                    # Si pas trouvé de chunks spécifiques, prendre tous les chunks de fichiers
                                    results = file_content_chunks
                                    st.info(f"📄 Contenu réel des fichiers trouvé : {len(file_content_chunks)} chunk(s) inclus")
                            else:
                                # Si pas d'action spécifique, prendre les meilleurs chunks de tous les fichiers
                                results = file_content_chunks[:n_results * 2]  # Prendre plus de chunks pour avoir tout le contenu
                                st.info(f"📄 Contenu réel des fichiers trouvé : {len(results)} chunk(s) inclus")
                        
                        # Si toujours pas de contenu de fichier, chercher dans TOUS les chunks chargés
                        # Même si on n'a pas de résultats de recherche sémantique
                        if not file_content_chunks:
                            # Si on a identifié une action (par ID ou nom), chercher TOUS ses chunks
                            if action_id_mentioned or file_name_mentioned:
                                if additional_kb_data:
                                    for kb_data in additional_kb_data:
                                        if kb_data and kb_data.get('chunks_with_embeddings'):
                                            matching_chunks = []
                                            for chunk in kb_data['chunks_with_embeddings']:
                                                chunk_action_id = chunk.get('action_id')
                                                chunk_file_name = chunk.get('document_filename', '')
                                                
                                                # Vérifier que c'est un fichier réel
                                                is_real_file = ('.xlsx' in chunk_file_name.lower() or 
                                                               '.pdf' in chunk_file_name.lower() or
                                                               chunk_file_name.lower().endswith('.xlsx') or
                                                               chunk_file_name.lower().endswith('.pdf'))
                                                
                                                if not is_real_file:
                                                    continue
                                                
                                                # Vérifier si c'est le bon fichier/action
                                                if action_id_mentioned:
                                                    if chunk_action_id == action_id_mentioned:
                                                        matching_chunks.append((0.98, chunk))
                                                elif file_name_mentioned:
                                                    if file_name_mentioned.lower() in chunk_file_name.lower():
                                                        matching_chunks.append((0.98, chunk))
                                            
                                            if matching_chunks:
                                                # Remplacer les résultats par le contenu réel
                                                results = matching_chunks
                                                st.success(f"✅ Contenu réel trouvé : {len(matching_chunks)} chunk(s) de l'action {action_id_mentioned or file_name_mentioned}")
                                                break
                            
                            # Si toujours rien mais qu'on a des résultats avec métadonnées, extraire l'action depuis les métadonnées
                            elif results:
                                # Chercher l'action_id ou le nom de fichier dans les résultats actuels
                                for _, chunk in results:
                                    result_action_id = chunk.get('action_id')
                                    result_file_name = chunk.get('document_filename', '')
                                    
                                    # Si on trouve une référence à une action dans les métadonnées, chercher son contenu
                                    if result_action_id:
                                        # Chercher TOUS les chunks de cette action dans additional_kb_data
                                        if additional_kb_data:
                                            for kb_data in additional_kb_data:
                                                if kb_data and kb_data.get('chunks_with_embeddings'):
                                                    matching_chunks = []
                                                    for chunk in kb_data['chunks_with_embeddings']:
                                                        chunk_action_id = chunk.get('action_id')
                                                        chunk_file_name = chunk.get('document_filename', '')
                                                        
                                                        # Vérifier que c'est un fichier réel
                                                        is_real_file = ('.xlsx' in chunk_file_name.lower() or 
                                                                       '.pdf' in chunk_file_name.lower())
                                                        
                                                        if is_real_file and chunk_action_id == result_action_id:
                                                            matching_chunks.append((0.98, chunk))
                                                    
                                                    if matching_chunks:
                                                        # Remplacer les résultats par le contenu réel
                                                        results = matching_chunks
                                                        st.success(f"✅ Contenu réel trouvé : {len(matching_chunks)} chunk(s) de l'action {result_action_id}")
                                                        break
                                        break
                                    
                                    # Sinon, essayer d'extraire l'ID depuis le texte des métadonnées
                                    elif 'action #' in result_file_name.lower() or 'liste complète' in result_file_name.lower():
                                        chunk_text = chunk.get('text', '')
                                        text_id_match = re.search(r'action\s*#?\s*(\d+)', chunk_text.lower())
                                        if text_id_match:
                                            extracted_action_id = int(text_id_match.group(1))
                                            # Chercher TOUS les chunks de cette action
                                            if additional_kb_data:
                                                for kb_data in additional_kb_data:
                                                    if kb_data and kb_data.get('chunks_with_embeddings'):
                                                        matching_chunks = []
                                                        for chunk in kb_data['chunks_with_embeddings']:
                                                            chunk_action_id = chunk.get('action_id')
                                                            chunk_file_name = chunk.get('document_filename', '')
                                                            
                                                            is_real_file = ('.xlsx' in chunk_file_name.lower() or 
                                                                           '.pdf' in chunk_file_name.lower())
                                                            
                                                            if is_real_file and chunk_action_id == extracted_action_id:
                                                                matching_chunks.append((0.98, chunk))
                                                        
                                                        if matching_chunks:
                                                            results = matching_chunks
                                                            st.success(f"✅ Contenu réel trouvé : {len(matching_chunks)} chunk(s) de l'action {extracted_action_id}")
                                                            break
                                            break
                        
                        # PRIORITÉ 2 : Si pas de contenu de fichier trouvé, chercher les métadonnées
                        # Mais seulement si on n'a pas déjà trouvé du contenu de fichier
                        if (not results or (results and len([r for r in results if r[0] >= 0.9]) == 0)) and additional_kb_data:
                            for kb_data in additional_kb_data:
                                if kb_data and kb_data.get('chunks_with_embeddings'):
                                    for chunk in kb_data['chunks_with_embeddings']:
                                        doc_name = chunk.get('document_filename', '')
                                        if 'Actions de Sensibilisation' in doc_name or 'liste complète' in doc_name.lower() or 'Actions de' in doc_name:
                                            # Créer un résultat avec une très bonne similarité pour forcer l'inclusion
                                            if not results:
                                                results = [(0.9, chunk)]  # Similarité très élevée
                                            else:
                                                # Ajouter en priorité même si on a déjà des résultats
                                                results.insert(0, (0.9, chunk))
                                            break
                                    if results and results[0][0] >= 0.9:
                                        break
                        
                        # PRIORITÉ 3 : Si toujours pas de contenu réel, charger directement depuis le fichier JSON
                        if not file_content_chunks and (action_id_mentioned or file_name_mentioned):
                            try:
                                from config.settings import EMBEDDINGS_ACTIONS_FILE
                                # Charger directement depuis le fichier JSON
                                direct_actions_data = load_embeddings_from_file(EMBEDDINGS_ACTIONS_FILE)
                                if direct_actions_data and direct_actions_data.get('chunks_with_embeddings'):
                                    matching_chunks = []
                                    for chunk in direct_actions_data['chunks_with_embeddings']:
                                        chunk_action_id = chunk.get('action_id')
                                        chunk_file_name = chunk.get('document_filename', '')
                                        
                                        # Vérifier que c'est un fichier réel
                                        is_real_file = ('.xlsx' in chunk_file_name.lower() or 
                                                       '.pdf' in chunk_file_name.lower() or
                                                       chunk_file_name.lower().endswith('.xlsx') or
                                                       chunk_file_name.lower().endswith('.pdf'))
                                        
                                        if not is_real_file:
                                            continue
                                        
                                        # Vérifier si c'est le bon fichier/action
                                        if action_id_mentioned:
                                            if chunk_action_id == action_id_mentioned:
                                                matching_chunks.append((0.98, chunk))
                                        elif file_name_mentioned:
                                            if file_name_mentioned.lower() in chunk_file_name.lower():
                                                matching_chunks.append((0.98, chunk))
                                    
                                    if matching_chunks:
                                        results = matching_chunks
                                        st.success(f"✅ Contenu réel chargé directement : {len(matching_chunks)} chunk(s) de l'action {action_id_mentioned or file_name_mentioned}")
                            except Exception as e:
                                st.warning(f"⚠️ Erreur lors du chargement direct: {e}")
                        
                        # PRIORITÉ 4 : Si toujours pas de résultats, charger les métadonnées depuis la base de données
                        if not results:
                            try:
                                actions_text = db.get_all_actions_for_rag()
                                if actions_text and "Aucune action" not in actions_text:
                                    # Créer un embedding à la volée
                                    actions_embedding = st.session_state.embedding_model.encode(
                                        actions_text,
                                        normalize_embeddings=True,
                                        convert_to_numpy=True
                                    )
                                    # Créer un chunk artificiel avec très haute similarité
                                    results = [(0.95, {
                                        'chunk_id': -1,
                                        'document_filename': 'Actions de Sensibilisation - Liste Complète',
                                        'text': actions_text,
                                        'page': 0,
                                        'embedding': actions_embedding.tolist()
                                    })]
                                    st.warning("⚠️ Seules les métadonnées sont disponibles, le contenu réel du fichier n'a pas été trouvé")
                            except Exception as e:
                                st.warning(f"⚠️ Erreur lors du chargement des actions: {e}")
            
            if results:
                # Générer la réponse avec prompt spécialisé pour Sensibilisation
                with st.spinner("Génération de la réponse avec Llama3..."):
                    context = format_context_for_llm(results)
                    
                    # MODE DEBUG : Afficher le contexte et le prompt
                    with st.expander("🔍 DEBUG - Contexte et Prompt envoyés au LLM", expanded=False):
                        st.markdown("### 📄 Chunks trouvés par la recherche:")
                        for i, (similarity, chunk) in enumerate(results, 1):
                            st.markdown(f"**Chunk {i}** (Similarité: {similarity:.4f})")
                            st.text(f"Document: {chunk.get('document_filename', 'N/A')}")
                            st.text(f"Page: {chunk.get('page', 'N/A')}")
                            st.text(f"Action ID: {chunk.get('action_id', 'N/A')}")
                            st.text(f"Texte (premiers 200 caractères): {chunk.get('text', '')[:200]}...")
                            st.markdown("---")
                        
                        st.markdown("### 📝 Contexte formaté envoyé au LLM:")
                        st.code(context, language="text")
                        
                        # Afficher le prompt complet
                        from rag.generator import generate_response_ollama
                        import inspect
                        # On va créer le prompt pour l'afficher
                        if kb_id == 'sensibilisation':
                            full_prompt = f"""Tu es un assistant expert en ISO 50001 et un expert certifié en gestion de l'énergie. 
Tu assistes les organisations dans la compréhension et la mise en conformité avec le chapitre Sensibilisation.

CONTEXTE (Chapitre Sensibilisation - ISO 50001 + Actions Réelles Effectuées):
{context}

QUESTION: {prompt}

INSTRUCTIONS:
- Tu es un expert ISO 50001 spécialisé dans l'évaluation de la conformité
- Réponds en te basant sur le contexte fourni qui inclut :
  1. Les exigences ISO 50001 du chapitre Sensibilisation
  2. Les actions de sensibilisation RÉELLES effectuées dans l'entreprise (liste des fichiers uploadés, dates, utilisateurs)

PRIORITÉS DE RÉPONSE (TRÈS IMPORTANT):
1. Si la question porte sur les ACTIONS RÉELLES, les CAMPAGNES, ou les FICHIERS UPLOADÉS, utilise UNIQUEMENT:
   - Les fichiers uploadés (contenu des PDF/Excel dans "document_filename" qui contient les noms de fichiers réels)
   - La section "Actions de Sensibilisation - Liste Complète" ou "Actions de [Nom Utilisateur]"
   - Les statistiques des actions
   
2. NE JAMAIS mentionner les pages de documents ISO (269, 271, etc.) quand on te parle d'actions réelles, campagnes, ou fichiers uploadés

3. Les documents ISO 50001 (pages 269-277) sont UNIQUEMENT pour les questions théoriques sur les exigences ISO, PAS pour les actions réelles

4. Si tu vois des noms de fichiers dans le contexte (ex: "action_1_fichier.pdf"), c'est un fichier réel uploadé - utilise son contenu pour répondre

5. Pour les questions sur les campagnes de sensibilisation, cherche dans les fichiers uploadés et la liste des actions

EXEMPLES:
- "Combien de sensibilisations ?" → Utilise la section STATISTIQUES, ignore les documents ISO
- "On a fait une campagne de sensibilisation ?" → Utilise les fichiers uploadés et la liste des actions, ignore les documents ISO
- "Sofien Messi a fait une action" → Utilise les actions de Sofien Messi de la base de données, ignore les documents ISO
- "Quelles actions ont été faites ?" → Liste les actions de la section "LISTE DÉTAILLÉE DES ACTIONS", ignore les documents ISO

RÈGLE D'OR: Si la question contient "campagne", "action", "fichier", "uploadé", "fait", "effectué" → Utilise UNIQUEMENT les fichiers et actions réelles, ignore complètement les documents ISO 50001.

- Sois précis et utilise les données réelles de la base de données et des fichiers uploadés
- Réponds en français
- Si aucune action n'est trouvée, dis-le clairement

RÉPONSE:"""
                        else:
                            # Pour les autres bases, utiliser le même prompt que sensibilisation (répondre sur documents)
                            full_prompt = f"""Tu es un assistant expert en ISO 50001 et un expert certifié en gestion de l'énergie. 
Tu assistes les organisations dans la compréhension et la mise en conformité avec les exigences ISO 50001.

CONTEXTE (Documents ISO 50001):
{context}

QUESTION: {prompt}

INSTRUCTIONS:
- Tu es un expert ISO 50001 spécialisé dans l'évaluation de la conformité
- Réponds en te basant sur le contexte fourni qui inclut les exigences ISO 50001
- Sois précis et utilise les informations des documents fournis
- Réponds en français
- Si l'information n'est pas dans le contexte, dis-le clairement

RÉPONSE:"""
                        
                        st.markdown("### 💬 Prompt complet envoyé au LLM:")
                        st.code(full_prompt, language="text")
                    
                    response = generate_response_ollama(prompt, context, kb_id=kb_id)
                
                # Afficher la réponse (comme app_streamlit.py)
                st.markdown(response)
                
                # Préparer les sources avec format_sources_for_display
                sources = format_sources_for_display(results)
                
                # Ajouter à l'historique
                st.session_state.chat_history.append({
                    "role": "assistant",
                    "content": response,
                    "sources": sources
                })
                
                # Afficher les sources avec informations complètes
                with st.expander("📎 Sources utilisées"):
                    for i, source in enumerate(sources, 1):
                        st.markdown(f"**Source {i}** (Score: {source['similarity']})")
                        st.text(f"Document: {source['document']}")
                        
                        if source.get('uploaded_by'):
                            st.text(f"👤 Uploadé par: {source['uploaded_by']}")
                        
                        if source.get('upload_date'):
                            st.text(f"📅 Date: {source['upload_date']}")
                        
                        if source.get('action_id'):
                            st.text(f"🆔 Action ID: {source['action_id']}")
                        
                        if source.get('page') != 'N/A' and source.get('page') != 0:
                            st.text(f"📄 Page: {source['page']}")
            else:
                # Fallback SIMPLE : Si aucune résultat trouvé, charger directement depuis le fichier JSON
                if kb_id == 'sensibilisation':
                    from utils.action_query_detector import detect_action_query
                    is_action_query, _ = detect_action_query(prompt)
                    
                    # Si ce n'est pas une question sur les actions, charger les chunks ISO spécifiques (pages 269-277)
                    if not is_action_query:
                        try:
                            # Charger directement depuis le fichier JSON
                            sensibilisation_file = get_kb_file_path('sensibilisation')
                            st.info(f"🔍 DEBUG: Chargement depuis {sensibilisation_file}")
                            
                            sensibilisation_data = load_embeddings_from_file(sensibilisation_file)
                            
                            if not sensibilisation_data:
                                st.warning(f"⚠️ DEBUG: Fichier {sensibilisation_file} non trouvé ou vide")
                            elif not sensibilisation_data.get('chunks_with_embeddings'):
                                st.warning(f"⚠️ DEBUG: Aucun chunk dans le fichier")
                            else:
                                st.info(f"🔍 DEBUG: {len(sensibilisation_data.get('chunks_with_embeddings', []))} chunks trouvés dans le fichier")
                            
                            chunks_to_use = []
                            if sensibilisation_data and sensibilisation_data.get('chunks_with_embeddings'):
                                # Compter les chunks par page pour debug
                                chunks_par_page = {}
                                for chunk in sensibilisation_data['chunks_with_embeddings']:
                                    page = chunk.get('page', 0)
                                    if page not in chunks_par_page:
                                        chunks_par_page[page] = 0
                                    chunks_par_page[page] += 1
                                
                                # Afficher les pages disponibles
                                pages_269_277 = [p for p in chunks_par_page.keys() if 269 <= p <= 277]
                                st.info(f"🔍 DEBUG: Pages 269-277 trouvées: {sorted(pages_269_277) if pages_269_277 else 'AUCUNE'}")
                                
                                # Prendre UNIQUEMENT les chunks ISO spécifiques (pages 269-277) sur la sensibilisation
                                for chunk in sensibilisation_data['chunks_with_embeddings']:
                                    doc_name = chunk.get('document_filename', '')
                                    page = chunk.get('page', 0)
                                    
                                    # Prendre seulement les chunks des pages ISO 269-277
                                    if 269 <= page <= 277:
                                        chunks_to_use.append((0.5, chunk))
                                        if len(chunks_to_use) >= 5:  # Prendre au moins 5 chunks
                                            break
                                
                                if not chunks_to_use:
                                    st.warning(f"⚠️ DEBUG: Aucun chunk trouvé pour les pages 269-277. Pages disponibles: {sorted(list(chunks_par_page.keys())[:20])}")
                            
                            if chunks_to_use:
                                # Utiliser ces chunks pour générer une réponse
                                context = format_context_for_llm(chunks_to_use)
                                response = generate_response_ollama(prompt, context, kb_id=kb_id)
                                
                                st.markdown(response)
                                
                                sources = format_sources_for_display(chunks_to_use)
                                st.session_state.chat_history.append({
                                    "role": "assistant",
                                    "content": response,
                                    "sources": sources
                                })
                                
                                with st.expander("📎 Sources utilisées"):
                                    for i, source in enumerate(sources, 1):
                                        st.markdown(f"**Source {i}** (Score: {source['similarity']})")
                                        st.text(f"Document: {source['document']}")
                                        if source.get('page') != 'N/A' and source.get('page') != 0:
                                            st.text(f"📄 Page: {source['page']}")
                                return
                        except Exception as e:
                            st.warning(f"⚠️ Erreur lors du chargement des chunks de fallback: {e}")
                
                # Si toujours rien, afficher le message d'erreur
                st.warning("Aucun document pertinent trouvé pour répondre à votre question.")
                st.session_state.chat_history.append({
                    "role": "assistant",
                    "content": "Aucun document pertinent trouvé."
                })


