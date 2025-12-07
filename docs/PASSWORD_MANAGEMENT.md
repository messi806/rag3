# 🔐 Gestion des Mots de Passe

## Vue d'ensemble

Le système de gestion des mots de passe utilise **bcrypt** pour hasher (crypter) les mots de passe de manière sécurisée. Les mots de passe ne sont **jamais stockés en clair** dans la base de données.

## 🔒 Comment ça fonctionne ?

### 1. **Stockage sécurisé**
- Les mots de passe sont hashés avec **bcrypt** avant d'être stockés
- Chaque hash contient un "salt" unique pour chaque mot de passe
- Format du hash : `$2b$10$...` (60 caractères)

### 2. **Vérification**
- Lors de la connexion, le mot de passe saisi est comparé au hash stocké
- La comparaison se fait via `bcrypt.checkpw()` qui est sécurisée contre les attaques par timing

### 3. **Migration automatique**
- Le système supporte les mots de passe en clair (pour migration)
- Lors de la sauvegarde, les mots de passe en clair sont automatiquement hashés
- Les hashs existants ne sont pas modifiés

## 📁 Structure des fichiers

```
data/
├── users.json          # Informations des utilisateurs (sans mots de passe)
└── passwords.json      # Mots de passe hashés
```

## 🔧 Fonctions principales

### `utils/password_manager.py`

#### `hash_password(password: str) -> str`
Hash un mot de passe en utilisant bcrypt.

```python
from utils.password_manager import hash_password

hashed = hash_password("monMotDePasse123")
# Résultat: $2b$10$N9qo8uLOickgx2ZMRZoMyeIjZAgcfl7p92ldGxad68LJZdL17lhWy
```

#### `verify_password_hash(hashed_password: str, password: str) -> bool`
Vérifie si un mot de passe correspond au hash.

```python
from utils.password_manager import verify_password_hash

is_valid = verify_password_hash(hashed, "monMotDePasse123")
# Retourne True si le mot de passe correspond
```

### `utils/database.py`

#### `verify_password(username: str, password: str) -> bool`
Vérifie le mot de passe d'un utilisateur (fonction principale utilisée pour l'authentification).

#### `save_passwords(passwords: Dict, hash_new_passwords: bool = True) -> bool`
Sauvegarde les mots de passe. Hash automatiquement les nouveaux mots de passe si `hash_new_passwords=True`.

## 🚀 Migration des mots de passe existants

Si vous avez des mots de passe en clair dans `passwords.json`, vous pouvez les migrer vers des hashs :

### Option 1 : Migration automatique
Les nouveaux mots de passe sont automatiquement hashés lors de la sauvegarde.

### Option 2 : Script de migration
Exécutez le script de migration (une seule fois) :

```bash
python scripts/migrate_passwords.py
```

Ce script :
- ✅ Détecte les mots de passe en clair
- ✅ Les hash avec bcrypt
- ✅ Sauvegarde les hashs dans `passwords.json`
- ✅ Préserve les hashs déjà existants

## 📝 Exemple de `passwords.json`

### Avant migration (en clair - ⚠️ NON SÉCURISÉ)
```json
{
    "sofienmessi123@gmail.com": "sofien123",
    "ahmed chawechi": "ahmed123"
}
```

### Après migration (hashés - ✅ SÉCURISÉ)
```json
{
    "sofienmessi123@gmail.com": "$2b$10$N9qo8uLOickgx2ZMRZoMyeIjZAgcfl7p92ldGxad68LJZdL17lhWy",
    "ahmed chawechi": "$2b$10$rBV2.jHxK8K8K8K8K8K8K8K8K8K8K8K8K8K8K8K8K8K8K8K8K8K8K8K"
}
```

## 🔐 Sécurité

### ✅ Avantages de bcrypt
- **Salt automatique** : Chaque hash a un salt unique
- **Résistant aux attaques** : Très lent à cracker (délibérément)
- **Standard industriel** : Utilisé par de nombreuses applications
- **Protection timing** : `checkpw()` est sécurisé contre les attaques par timing

### ⚠️ Bonnes pratiques
1. **Ne jamais** stocker les mots de passe en clair
2. **Ne jamais** logger les mots de passe
3. **Toujours** utiliser `hash_password()` pour créer de nouveaux hashs
4. **Toujours** utiliser `verify_password_hash()` pour vérifier

## 🔄 Flux d'authentification

```
1. Utilisateur saisit email/mot de passe
   ↓
2. verify_password() est appelée
   ↓
3. Récupération du hash depuis passwords.json
   ↓
4. verify_password_hash() compare le mot de passe au hash
   ↓
5. Si correspond → Connexion réussie
   Si non → Erreur d'authentification
```

## 📊 Ajout d'un nouvel utilisateur

Lors de l'ajout d'un utilisateur via la page Admin :

1. Le mot de passe est saisi en clair dans le formulaire
2. `save_passwords()` est appelée avec `hash_new_passwords=True`
3. Le mot de passe est automatiquement hashé avant sauvegarde
4. Seul le hash est stocké dans `passwords.json`

## 🛠️ Dépannage

### Problème : Les mots de passe ne fonctionnent plus après migration
- Vérifiez que le script de migration s'est bien exécuté
- Vérifiez le format des hashs dans `passwords.json` (doivent commencer par `$2b$`)

### Problème : Erreur "bcrypt not found"
- Installez bcrypt : `pip install bcrypt==4.1.2`
- Vérifiez que `requirements.txt` contient bcrypt

### Problème : Mots de passe en clair toujours visibles
- Exécutez le script de migration : `python scripts/migrate_passwords.py`
- Ou modifiez manuellement `save_passwords()` pour forcer le hachage



