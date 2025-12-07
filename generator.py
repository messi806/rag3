"""
Génération de réponses avec LLM
"""
import ollama
from typing import Optional

def generate_response_ollama(question: str, context: str, model: str = "llama3", kb_id: str = None) -> str:
    """
    Génère une réponse avec Ollama (Llama3)
    
    Args:
        question: Question de l'utilisateur
        context: Contexte extrait des documents
        model: Nom du modèle Ollama à utiliser
        kb_id: ID de la base de connaissances (pour utiliser un prompt spécialisé)
        
    Returns:
        Réponse générée par le LLM
    """
    # Prompt spécialisé pour Sensibilisation (pages 269-277 du document ISO 50001)
    if kb_id == 'sensibilisation':
        prompt = f"""Tu es un assistant expert en ISO 50001 spécialisé dans le chapitre Sensibilisation.
Tu assistes les organisations dans la compréhension et la mise en conformité avec les exigences de sensibilisation de la norme ISO 50001.

CONTEXTE (Chapitre Sensibilisation - ISO 50001, pages 269-277):
{context}

QUESTION: {question}

INSTRUCTIONS:
- Tu es un expert ISO 50001 spécialisé dans la sensibilisation et la formation en gestion de l'énergie
- Réponds UNIQUEMENT en te basant sur le contexte fourni qui contient les exigences ISO 50001 du chapitre Sensibilisation (pages 269-277)
- Sois précis et cite les informations exactes du document ISO 50001
- Réponds en français de manière claire et structurée
- Si l'information demandée n'est pas dans le contexte fourni, dis-le clairement
- Ne mentionne pas les numéros de pages dans ta réponse, sauf si c'est pertinent pour la compréhension
- Focus sur les exigences, les obligations et les bonnes pratiques de sensibilisation selon ISO 50001

RÉPONSE:"""
    else:
        # Pour les autres bases, utiliser le même prompt que sensibilisation (répondre sur documents)
        prompt = f"""Tu es un assistant expert en ISO 50001 et un expert certifié en gestion de l'énergie. 
Tu assistes les organisations dans la compréhension et la mise en conformité avec les exigences ISO 50001.

CONTEXTE (Documents ISO 50001):
{context}

QUESTION: {question}

INSTRUCTIONS:
- Tu es un expert ISO 50001 spécialisé dans l'évaluation de la conformité
- Réponds en te basant sur le contexte fourni qui inclut les exigences ISO 50001
- Sois précis et utilise les informations des documents fournis
- Réponds en français
- Si l'information n'est pas dans le contexte, dis-le clairement

RÉPONSE:"""
    
    try:
        response = ollama.chat(
            model=model,
            messages=[{"role": "user", "content": prompt}]
        )
        return response['message']['content']
    except Exception as e:
        return f"Erreur lors de la génération: {str(e)}"




