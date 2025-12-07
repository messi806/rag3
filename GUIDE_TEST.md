# 🧪 Guide de Test de l'Application

## 📋 Prérequis

1. **Python 3.8+** installé
2. **Environnement virtuel** activé (recommandé)
3. **Dépendances** installées

## 🚀 Installation et Lancement

### Étape 1 : Installer les dépendances

```bash
pip install -r requirements.txt
```

Les dépendances incluent :
- `streamlit==1.28.0` - Framework web
- `bcrypt==4.1.2` - Hachage des mots de passe

### Étape 2 : Lancer l'application

```bash
streamlit run app.py
```

L'application s'ouvrira automatiquement dans votre navigateur à l'adresse :
- **URL locale** : `http://localhost:8501`

## 👤 Comptes de Test Disponibles

### Compte Administrateur
- **Identifiant** : `sofienmessi123@gmail.com` ou `sofien messi`
- **Mot de passe** : `sofien123`
- **Rôle** : `admin`
- **Direction** : `direction informatique`

### Compte Utilisateur 1
- **Identifiant** : `ahmed chawechi` ou `ahmedchawechi`
- **Mot de passe** : `ahmed123`
- **Rôle** : `equipe energie`
- **Direction** : `direction general`

### Compte Utilisateur 2
- **Identifiant** : `hatim` ou `hatim hatim`
- **Mot de passe** : `hatim123`
- **Rôle** : `user`
- **Direction** : `direction de production`

## ✅ Checklist de Test

### 1. Test d'Authentification

#### Test 1.1 : Connexion réussie (Admin)
- [ ] Ouvrir l'application
- [ ] Entrer : `sofienmessi123@gmail.com` / `sofien123`
- [ ] Cliquer sur "Se connecter"
- [ ] Vérifier : Message de bienvenue affiché
- [ ] Vérifier : Page d'accueil avec navbar et sidebar

#### Test 1.2 : Connexion réussie (User)
- [ ] Se déconnecter si connecté
- [ ] Entrer : `hatim` / `hatim123`
- [ ] Cliquer sur "Se connecter"
- [ ] Vérifier : Connexion réussie
- [ ] Vérifier : Pas d'accès à la page Admin

#### Test 1.3 : Connexion échouée
- [ ] Se déconnecter
- [ ] Entrer : `test@test.com` / `mauvaispassword`
- [ ] Cliquer sur "Se connecter"
- [ ] Vérifier : Message d'erreur affiché

#### Test 1.4 : Champs vides
- [ ] Laisser les champs vides
- [ ] Cliquer sur "Se connecter"
- [ ] Vérifier : Message d'avertissement affiché

### 2. Test de Navigation

#### Test 2.1 : Navigation entre pages
- [ ] Se connecter en tant qu'admin
- [ ] Cliquer sur "📊 Dashboard" dans la sidebar
- [ ] Vérifier : Page Dashboard s'affiche
- [ ] Cliquer sur "📄 Documents"
- [ ] Vérifier : Page Documents s'affiche
- [ ] Cliquer sur "⚙️ Paramètres" (Admin uniquement)
- [ ] Vérifier : Page Admin s'affiche

#### Test 2.2 : Déconnexion
- [ ] Cliquer sur "🚪 Se déconnecter"
- [ ] Vérifier : Retour à la page de connexion
- [ ] Vérifier : Session réinitialisée

### 3. Test de la Page Admin

#### Test 3.1 : Accès Admin
- [ ] Se connecter en tant qu'admin (`sofienmessi123@gmail.com`)
- [ ] Accéder à la page Admin
- [ ] Vérifier : Page Admin accessible

#### Test 3.2 : Accès refusé (User)
- [ ] Se connecter en tant qu'utilisateur (`hatim`)
- [ ] Essayer d'accéder à `/pages/3_Admin.py`
- [ ] Vérifier : Message d'accès refusé

#### Test 3.3 : Ajouter un utilisateur
- [ ] Se connecter en tant qu'admin
- [ ] Aller dans la page Admin
- [ ] Cliquer sur "➕ Ajouter un utilisateur"
- [ ] Remplir le formulaire :
  - Nom : `test`
  - Prénom : `user`
  - Email : `test@test.com`
  - Rôle : `user`
  - Direction : `test direction`
  - Mot de passe : `test123`
- [ ] Cliquer sur "✅ Ajouter"
- [ ] Vérifier : Message de succès
- [ ] Vérifier : Nouvel utilisateur dans le tableau

#### Test 3.4 : Réinitialiser un mot de passe
- [ ] Dans la page Admin
- [ ] Cliquer sur "🔑 Réinitialiser mot de passe"
- [ ] Sélectionner un utilisateur
- [ ] Entrer un nouveau mot de passe : `newpass123`
- [ ] Cliquer sur "🔄 Réinitialiser"
- [ ] Vérifier : Message de succès
- [ ] Se déconnecter
- [ ] Se connecter avec le nouveau mot de passe
- [ ] Vérifier : Connexion réussie

#### Test 3.5 : Générer un mot de passe aléatoire
- [ ] Dans "🔑 Réinitialiser mot de passe"
- [ ] Sélectionner un utilisateur
- [ ] Cliquer sur "🎲 Générer"
- [ ] Vérifier : Mot de passe généré dans le champ
- [ ] Cliquer sur "🔄 Réinitialiser"
- [ ] Vérifier : Mot de passe affiché après réinitialisation

#### Test 3.6 : Supprimer un utilisateur
- [ ] Dans la page Admin
- [ ] Cliquer sur "🗑️ Supprimer un utilisateur"
- [ ] Sélectionner un utilisateur (de préférence un utilisateur de test)
- [ ] Cliquer sur "🗑️ Supprimer"
- [ ] Vérifier : Message de succès
- [ ] Vérifier : Utilisateur retiré du tableau
- [ ] Essayer de se connecter avec cet utilisateur
- [ ] Vérifier : Connexion impossible

### 4. Test des Pages

#### Test 4.1 : Page Dashboard
- [ ] Se connecter
- [ ] Accéder au Dashboard
- [ ] Vérifier : Métriques affichées
- [ ] Vérifier : Graphiques affichés

#### Test 4.2 : Page Documents
- [ ] Accéder à la page Documents
- [ ] Vérifier : Onglets (Liste, Upload, Recherche)
- [ ] Tester l'upload d'un fichier (si implémenté)

### 5. Test de Sécurité

#### Test 5.1 : Protection des pages
- [ ] Se déconnecter
- [ ] Essayer d'accéder directement à `/pages/1_Dashboard.py`
- [ ] Vérifier : Message d'erreur et redirection

#### Test 5.2 : Hachage des mots de passe
- [ ] Ajouter un nouvel utilisateur via Admin
- [ ] Ouvrir `data/passwords.json`
- [ ] Vérifier : Le mot de passe est hashé (commence par `$2b$`)

## 🐛 Dépannage

### Problème : "Module not found"
**Solution** : Vérifier que toutes les dépendances sont installées
```bash
pip install -r requirements.txt
```

### Problème : "Port already in use"
**Solution** : Changer le port dans `.streamlit/config.toml` ou arrêter l'autre instance

### Problème : "File not found: .streamlit/style.css"
**Solution** : Vérifier que le dossier `.streamlit` existe et contient `style.css`

### Problème : Les mots de passe ne fonctionnent pas
**Solution** : 
1. Vérifier le format dans `data/passwords.json`
2. Si en clair, exécuter le script de migration :
   ```bash
   python scripts/migrate_passwords.py
   ```

### Problème : Erreur de connexion
**Solution** :
1. Vérifier que `data/users.json` et `data/passwords.json` existent
2. Vérifier le format JSON (valide)
3. Vérifier que les clés dans `passwords.json` correspondent aux emails/fullnames

## 📊 Résultats Attendus

### Après tous les tests réussis :
- ✅ Authentification fonctionnelle
- ✅ Navigation entre pages
- ✅ Gestion des utilisateurs (CRUD)
- ✅ Réinitialisation des mots de passe
- ✅ Protection des pages admin
- ✅ Hachage sécurisé des mots de passe
- ✅ Interface utilisateur responsive

## 🎯 Tests Rapides (5 minutes)

Pour un test rapide :

1. **Lancer l'app** : `streamlit run app.py`
2. **Se connecter** : `sofienmessi123@gmail.com` / `sofien123`
3. **Tester Admin** : Ajouter un utilisateur, réinitialiser un mot de passe
4. **Tester Navigation** : Visiter Dashboard, Documents, Admin
5. **Se déconnecter** : Vérifier la déconnexion

## 📝 Notes

- Les mots de passe sont automatiquement hashés lors de l'ajout/réinitialisation
- Les utilisateurs peuvent se connecter avec leur email, fullname, ou "nom prenom"
- La page Admin est uniquement accessible aux utilisateurs avec le rôle "admin"
- Toutes les données sont stockées dans des fichiers JSON dans le dossier `data/`



