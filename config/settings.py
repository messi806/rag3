"""
Paramètres de configuration pour le système RAG
"""
import os

# Nombre de résultats par défaut pour la recherche
N_RESULTS = 3

# Modèle d'embedding à utiliser
EMBEDDING_MODEL_NAME = "paraphrase-multilingual-MiniLM-L12-v2"

# Chemin vers les fichiers d'embeddings (à adapter selon votre structure)
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EMBEDDINGS_DIR = os.path.join(BASE_DIR, "embeddings")

# Fichier d'embeddings pour les actions de sensibilisation
EMBEDDINGS_ACTIONS_FILE = os.path.join(EMBEDDINGS_DIR, "actions_embeddings.json")

# Message de bienvenue
WELCOME_MESSAGE = """👋 Bienvenue sur la page de Sensibilisation !

Je suis votre assistant expert en ISO 50001, spécialisé dans le chapitre Sensibilisation.

Je peux vous aider à :
- 📚 Comprendre les exigences ISO 50001 sur la sensibilisation
- 📊 Analyser les actions de sensibilisation effectuées
- 📄 Consulter les documents et fichiers uploadés
- 💬 Répondre à vos questions sur la conformité

Posez-moi votre question ci-dessous !"""

