"""
Script de migration pour hasher les mots de passe existants
À exécuter une seule fois pour migrer les mots de passe en clair vers des hashs
"""

import sys
import os

# Ajouter le répertoire parent au path pour importer les modules
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils.database import load_passwords, save_passwords
from utils.password_manager import hash_password, is_hashed


def migrate_passwords():
    """Migre tous les mots de passe en clair vers des hashs"""
    print("🔄 Migration des mots de passe...")
    
    # Charger les mots de passe actuels
    passwords = load_passwords()
    
    if not passwords:
        print("❌ Aucun mot de passe trouvé")
        return
    
    # Vérifier combien sont déjà hashés
    hashed_count = sum(1 for pwd in passwords.values() if is_hashed(pwd))
    plain_count = len(passwords) - hashed_count
    
    print(f"📊 État actuel: {hashed_count} hashés, {plain_count} en clair")
    
    if plain_count == 0:
        print("✅ Tous les mots de passe sont déjà hashés!")
        return
    
    # Hasher les mots de passe en clair
    print(f"🔐 Hachage de {plain_count} mot(s) de passe...")
    hashed_passwords = {}
    
    for key, value in passwords.items():
        if is_hashed(value):
            # Déjà hashé, garder tel quel
            hashed_passwords[key] = value
            print(f"  ✓ {key}: déjà hashé")
        else:
            # Hasher le mot de passe
            hashed_passwords[key] = hash_password(value)
            print(f"  ✓ {key}: hashé avec succès")
    
    # Sauvegarder les mots de passe hashés
    if save_passwords(hashed_passwords, hash_new_passwords=False):
        print("✅ Migration terminée avec succès!")
        print("⚠️  Les mots de passe en clair ont été remplacés par des hashs")
    else:
        print("❌ Erreur lors de la sauvegarde")


if __name__ == "__main__":
    migrate_passwords()



