"""
Page Sensibilisation
Page de sensibilisation avec système de chat RAG
"""

import streamlit as st
import os
import numpy as np
from sentence_transformers import SentenceTransformer
from utils.auth import init_session_state
from components.sidebar import render_sidebar
from components.navbar import render_navbar
from search import search_similar_chunks
from formatters import format_context_for_llm, format_sources_for_display
from generator import generate_response_ollama
from model_loader import load_embedding_model
from utils.pdf_embeddings import create_pdf_embeddings, load_pdf_embeddings
from config.settings import EMBEDDINGS_DIR

# Chemin de l'icône (depuis le répertoire racine)
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ICON_PATH = os.path.join(BASE_DIR, "ICONE.png")

# Configuration de la page
st.set_page_config(
    page_title="M2S - Sensibilisation",
    page_icon=ICON_PATH,
    layout="wide"
)

# Initialisation et vérification de l'authentification
init_session_state()

if not st.session_state.get('authenticated', False):
    st.error("🔒 Vous devez être connecté pour accéder à cette page")
    st.info("Veuillez vous connecter depuis la page d'accueil")
    st.stop()

# Affichage des composants
render_navbar()
render_sidebar()

# Contenu de la page
st.title("📚 Sensibilisation")
st.markdown("---")

# Initialiser le modèle d'embedding dans session_state
if 'embedding_model' not in st.session_state:
    with st.spinner("⏳ Chargement du modèle d'embedding..."):
        try:
            st.session_state.embedding_model = load_embedding_model()
        except Exception as e:
            st.error(f"Erreur lors du chargement du modèle: {e}")
            st.session_state.embedding_model = None

# Initialiser l'historique du chat
if 'chat_history' not in st.session_state:
    st.session_state.chat_history = []

# Message de bienvenue
if not st.session_state.chat_history:
    welcome_message = """👋 Bienvenue sur la page de Sensibilisation !

Je suis votre assistant expert en ISO 50001, spécialisé dans le chapitre Sensibilisation.

Je peux vous aider à :
- 📚 Comprendre les exigences ISO 50001 sur la sensibilisation
- 📊 Analyser les actions de sensibilisation effectuées
- 📄 Consulter les documents et fichiers uploadés
- 💬 Répondre à vos questions sur la conformité

Posez-moi votre question ci-dessous !"""
    
    st.session_state.chat_history.append({
        "role": "assistant",
        "content": welcome_message
    })

# Initialiser les données de la base de connaissances
if 'kb_data_sensibilisation' not in st.session_state:
    st.session_state.kb_data_sensibilisation = {
        'embeddings_data': {},
        'name': 'Sensibilisation',
        'filter_documents': None,
        'filter_keywords': None
    }

# Configuration des embeddings
PDF_PATH = os.path.join(BASE_DIR, "soi10005.pdf")
EMBEDDINGS_FILE = os.path.join(EMBEDDINGS_DIR, "soi10005_pages_269_277.json")
START_PAGE = 269
END_PAGE = 277

# Créer le dossier embeddings s'il n'existe pas
os.makedirs(EMBEDDINGS_DIR, exist_ok=True)

# Charger les embeddings depuis le fichier (sans création automatique)
if not st.session_state.kb_data_sensibilisation.get('embeddings_data'):
    embeddings_data = load_pdf_embeddings(EMBEDDINGS_FILE)
    if embeddings_data:
        st.session_state.kb_data_sensibilisation['embeddings_data'] = embeddings_data
        st.session_state.embeddings_loaded = True
    else:
        st.session_state.embeddings_loaded = False

# Section de setup pour créer les embeddings (une seule fois)
if not st.session_state.kb_data_sensibilisation.get('embeddings_data'):
    st.warning("⚠️ Les embeddings ne sont pas encore créés. Vous devez les créer une fois avant d'utiliser le système.")
    
    with st.expander("🔧 Setup - Créer les embeddings (une seule fois)", expanded=True):
        st.info(f"""
        **Instructions :**
        - Cette opération va créer les embeddings des pages **{START_PAGE}-{END_PAGE}** du fichier `soi10005.pdf`
        - Cette opération ne doit être effectuée **qu'une seule fois**
        - Les embeddings seront sauvegardés dans : `{EMBEDDINGS_FILE}`
        - Temps estimé : 1-2 minutes
        """)
        
        if os.path.exists(PDF_PATH):
            if st.button("🚀 Créer les embeddings", type="primary", use_container_width=True):
                with st.spinner(f"⏳ Création des embeddings pour les pages {START_PAGE}-{END_PAGE}... Cela peut prendre quelques minutes."):
                    try:
                        embeddings_data = create_pdf_embeddings(
                            PDF_PATH,
                            START_PAGE,
                            END_PAGE,
                            save_path=EMBEDDINGS_FILE
                        )
                        st.session_state.kb_data_sensibilisation['embeddings_data'] = embeddings_data
                        st.session_state.embeddings_loaded = True
                        st.success(f"✅ Embeddings créés et sauvegardés avec succès !")
                        st.success(f"📊 {embeddings_data.get('total_embeddings', 0)} chunks créés pour les pages {START_PAGE}-{END_PAGE}")
                        st.info("🔄 Rechargez la page pour utiliser le système de chat.")
                        st.rerun()
                    except Exception as e:
                        st.error(f"❌ Erreur lors de la création des embeddings: {e}")
                        st.exception(e)
        else:
            st.error(f"❌ Fichier PDF non trouvé : {PDF_PATH}")
            st.info("Assurez-vous que le fichier `soi10005.pdf` est présent dans le répertoire racine du projet.")
else:
    # Afficher un message de confirmation si les embeddings sont chargés
    total_chunks = st.session_state.kb_data_sensibilisation['embeddings_data'].get('total_embeddings', 0)
    if total_chunks > 0:
        st.success(f"✅ Embeddings chargés : {total_chunks} chunks des pages {START_PAGE}-{END_PAGE}")

# Fonction pour gérer les questions
def handle_question(prompt: str):
    """Gère une question de l'utilisateur"""
    # Vérifier que les embeddings sont chargés
    if not st.session_state.kb_data_sensibilisation.get('embeddings_data'):
        st.error("❌ Les embeddings ne sont pas chargés. Veuillez d'abord créer les embeddings dans la section Setup ci-dessus.")
        return
    
    if not st.session_state.embedding_model:
        st.error("❌ Le modèle d'embedding n'est pas chargé")
        return
    
    # Ajouter la question à l'historique
    st.session_state.chat_history.append({"role": "user", "content": prompt})
    
    with st.chat_message("assistant", avatar="🤖"):
        with st.spinner("🔍 Recherche en cours..."):
            # Recherche sémantique - UNIQUEMENT dans les pages 269-277
            results = search_similar_chunks(
                prompt,
                st.session_state.embedding_model,
                st.session_state.kb_data_sensibilisation.get('embeddings_data', {}),
                n_results=3,
                filter_documents=st.session_state.kb_data_sensibilisation.get('filter_documents'),
                filter_pages=(START_PAGE, END_PAGE),  # Filtrer uniquement les pages 269-277
                filter_keywords=st.session_state.kb_data_sensibilisation.get('filter_keywords'),
                additional_kb_data=None
            )
            
            if results:
                # Formater le contexte pour le LLM
                context = format_context_for_llm(results)
                
                # Générer la réponse
                response = generate_response_ollama(
                    prompt, 
                    context, 
                    kb_id='sensibilisation'
                )
                
                # Afficher la réponse
                st.markdown(response)
                
                # Préparer les sources
                sources = format_sources_for_display(results)
                
                # Afficher les sources
                with st.expander("📎 Sources utilisées"):
                    for i, source in enumerate(sources, 1):
                        st.markdown(f"**Source {i}** (Score: {source['similarity']})")
                        st.text(f"Document: {source['document']}")
                        if source.get('page') != 'N/A' and source.get('page') != 0:
                            st.text(f"Page: {source['page']}")
                
                # Ajouter à l'historique
                st.session_state.chat_history.append({
                    "role": "assistant",
                    "content": response,
                    "sources": sources
                })
            else:
                # Aucun résultat trouvé
                response = "Je n'ai pas trouvé d'informations pertinentes dans la base de connaissances pour répondre à votre question. Veuillez reformuler ou vérifier que les documents sont bien chargés."
                st.info(response)
                st.session_state.chat_history.append({
                    "role": "assistant",
                    "content": response
                })

# Afficher l'interface de chat uniquement si les embeddings sont chargés
if st.session_state.kb_data_sensibilisation.get('embeddings_data'):
    # Afficher l'historique du chat
    for message in st.session_state.chat_history:
        avatar = "🤖" if message["role"] == "assistant" else None
        with st.chat_message(message["role"], avatar=avatar):
            st.markdown(message["content"])
            if "sources" in message:
                with st.expander("📎 Sources utilisées"):
                    for source in message["sources"]:
                        st.text(f"Document: {source['document']}")
                        if source.get('page') != 'N/A' and source.get('page') != 0:
                            st.text(f"Page: {source.get('page')}")

    # Zone de saisie
    if prompt := st.chat_input("Posez votre question sur la sensibilisation..."):
        handle_question(prompt)
        st.rerun()
    
    # Bouton pour effacer l'historique
    if len(st.session_state.chat_history) > 1:
        col1, col2, col3 = st.columns([1, 1, 1])
        with col2:
            if st.button("🗑️ Effacer l'historique", use_container_width=True):
                st.session_state.chat_history = []
                st.rerun()
else:
    # Message si les embeddings ne sont pas chargés
    st.info("💡 Créez d'abord les embeddings dans la section Setup ci-dessus pour utiliser le système de chat.")

# Information sur le système
with st.expander("ℹ️ Information sur le système"):
    if st.session_state.kb_data_sensibilisation.get('embeddings_data'):
        total_chunks = st.session_state.kb_data_sensibilisation['embeddings_data'].get('total_embeddings', 0)
        st.success(f"""
        **Système opérationnel :**
        - ✅ Embeddings chargés : {total_chunks} chunks
        - 📄 Pages indexées : {START_PAGE}-{END_PAGE} du fichier `soi10005.pdf`
        - 🔍 Recherche sémantique activée
        
        Vous pouvez maintenant poser vos questions sur la sensibilisation ISO 50001.
        """)
    else:
        st.info("""
        **Système en attente de configuration :**
        - ⚠️ Les embeddings doivent être créés une fois via la section Setup
        - 📄 Pages à indexer : 269-277 du fichier `soi10005.pdf`
        - 🔍 Une fois créés, les embeddings seront automatiquement chargés à chaque ouverture
        
        **Note:** La création des embeddings ne doit être effectuée qu'une seule fois.
        """)
