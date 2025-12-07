# Base de données JSON

Ce dossier contient les fichiers JSON pour la gestion des utilisateurs et des mots de passe.

## Fichiers

### `users.json`
Contient les informations des utilisateurs avec les attributs suivants :
- `id` : Identifiant unique
- `nom` : Nom de l'utilisateur
- `prenom` : Prénom de l'utilisateur
- `fullname` : Nom complet
- `role` : Rôle de l'utilisateur (admin, user, equipe energie, etc.)
- `email` : Adresse email
- `direction` : Direction de l'utilisateur

### `passwords.json`
Contient les mots de passe des utilisateurs. Les clés peuvent être :
- L'email de l'utilisateur
- Le nom complet (fullname)
- Une combinaison nom+prenom

**⚠️ Note de sécurité** : En production, les mots de passe doivent être hashés (bcrypt, argon2, etc.)

## Structure des données

### Exemple users.json
```json
[
    {
        "id": 1,
        "nom": "sofien",
        "prenom": "messi",
        "fullname": "sofien messi",
        "role": "admin",
        "email": "sofienmessi123@gmail.com",
        "direction": "direction informatique"
    }
]
```

### Exemple passwords.json
```json
{
    "sofienmessi123@gmail.com": "sofien123",
    "sofien messi": "sofien123"
}
```

## Utilisation

Les fonctions de gestion de la base de données sont dans `utils/database.py` :
- `load_users()` : Charge tous les utilisateurs
- `get_user_by_email(email)` : Récupère un utilisateur par email
- `get_user_by_username(username)` : Récupère un utilisateur par nom d'utilisateur
- `verify_password(username, password)` : Vérifie un mot de passe
- `add_user(user_data)` : Ajoute un nouvel utilisateur
- `update_user(user_id, user_data)` : Met à jour un utilisateur
- `delete_user(user_id)` : Supprime un utilisateur



