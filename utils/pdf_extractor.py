"""
Extraction de texte depuis des fichiers PDF
"""
import os
from typing import List, Dict, Optional
try:
    import PyPDF2
except ImportError:
    PyPDF2 = None


def extract_pages_from_pdf(pdf_path: str, start_page: int, end_page: int) -> List[Dict]:
    """
    Extrait le texte des pages spécifiées d'un PDF
    
    Args:
        pdf_path: Chemin vers le fichier PDF
        start_page: Numéro de la première page (1-indexed)
        end_page: Numéro de la dernière page (1-indexed)
        
    Returns:
        Liste de dictionnaires avec le texte de chaque page
    """
    if PyPDF2 is None:
        raise ImportError("PyPDF2 n'est pas installé. Installez-le avec: pip install PyPDF2")
    
    if not os.path.exists(pdf_path):
        raise FileNotFoundError(f"Le fichier PDF n'existe pas: {pdf_path}")
    
    extracted_pages = []
    
    try:
        with open(pdf_path, 'rb') as file:
            pdf_reader = PyPDF2.PdfReader(file)
            total_pages = len(pdf_reader.pages)
            
            # Ajuster les numéros de pages (PyPDF2 utilise 0-indexed)
            start_idx = max(0, start_page - 1)
            end_idx = min(total_pages - 1, end_page - 1)
            
            if start_idx > end_idx:
                return []
            
            for page_num in range(start_idx, end_idx + 1):
                page = pdf_reader.pages[page_num]
                text = page.extract_text()
                
                if text.strip():  # Ignorer les pages vides
                    extracted_pages.append({
                        "filename": os.path.basename(pdf_path),
                        "text": text,
                        "page": page_num + 1,  # 1-indexed pour l'affichage
                        "total_pages": total_pages
                    })
    
    except Exception as e:
        raise Exception(f"Erreur lors de l'extraction du PDF: {str(e)}")
    
    return extracted_pages


def extract_specific_pages(pdf_path: str, pages: List[int]) -> List[Dict]:
    """
    Extrait le texte de pages spécifiques d'un PDF
    
    Args:
        pdf_path: Chemin vers le fichier PDF
        pages: Liste des numéros de pages à extraire (1-indexed)
        
    Returns:
        Liste de dictionnaires avec le texte de chaque page
    """
    if PyPDF2 is None:
        raise ImportError("PyPDF2 n'est pas installé. Installez-le avec: pip install PyPDF2")
    
    if not os.path.exists(pdf_path):
        raise FileNotFoundError(f"Le fichier PDF n'existe pas: {pdf_path}")
    
    extracted_pages = []
    
    try:
        with open(pdf_path, 'rb') as file:
            pdf_reader = PyPDF2.PdfReader(file)
            total_pages = len(pdf_reader.pages)
            
            for page_num in pages:
                # Convertir en 0-indexed
                page_idx = page_num - 1
                
                if 0 <= page_idx < total_pages:
                    page = pdf_reader.pages[page_idx]
                    text = page.extract_text()
                    
                    if text.strip():  # Ignorer les pages vides
                        extracted_pages.append({
                            "filename": os.path.basename(pdf_path),
                            "text": text,
                            "page": page_num,
                            "total_pages": total_pages
                        })
    
    except Exception as e:
        raise Exception(f"Erreur lors de l'extraction du PDF: {str(e)}")
    
    return extracted_pages


