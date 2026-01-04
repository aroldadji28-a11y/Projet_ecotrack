#!/bin/bash

# SCRIPT AUTOMATISÉ DE DÉPLOIEMENT PYTHONANYWHERE

echo "=== DÉPLOIEMENT AUTOMATISÉ ECOTRACK SUR PYTHONANYWHERE ==="

# Variables à personnaliser
GITHUB_USERNAME="votre_username"
PYTHONANYWHERE_USERNAME="votre_username"
REPO_NAME="ecotrack"
DOMAIN="${PYTHONANYWHERE_USERNAME}.pythonanywhere.com"

echo "Configuration :"
echo "- GitHub Username: $GITHUB_USERNAME"
echo "- PythonAnywhere Username: $PYTHONANYWHERE_USERNAME"
echo "- Domain: $DOMAIN"
echo "- Repository: $REPO_NAME"

echo ""
echo "ÉTAPE 1: Préparation locale..."
cd "c:/Users/XEPTION/Biblio 2/venv/ecotrack"

# Créer requirements.txt
pip freeze > requirements.txt
echo "✅ requirements.txt créé"

# Mettre à jour settings.py pour production
cat > ecotrack/settings_prod.py << EOF
import os
from .settings import *

# Configuration pour PythonAnywhere
ALLOWED_HOSTS = ['$DOMAIN', 'www.$DOMAIN']

# Configuration de la base de données
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': os.path.join(BASE_DIR, '$PYTHONANYWHERE_USERNAME.db'),
    }
}

# Fichiers statiques
STATIC_URL = '/static/'
STATIC_ROOT = os.path.join(BASE_DIR, 'staticfiles')

# Sécurité
DEBUG = False
SECURE_SSL_REDIRECT = True
SECURE_HSTS_SECONDS = 31536000
SECURE_HSTS_INCLUDE_SUBDOMAINS = True
SECURE_HSTS_PRELOAD = True

# Session
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
EOF

echo "✅ settings_prod.py créé"

echo ""
echo "ÉTAPE 2: Configuration Git..."

# Initialiser Git si pas déjà fait
if [ ! -d ".git" ]; then
    git init
    echo "✅ Git initialisé"
fi

# Ajouter tous les fichiers
git add .
git commit -m "Automated commit - Ready for PythonAnywhere deployment"
echo "✅ Commit Git créé"

# Ajouter remote si pas déjà configuré
if ! git remote get-url origin > /dev/null 2>&1; then
    git remote add origin https://github.com/$GITHUB_USERNAME/$REPO_NAME.git
    echo "✅ Remote Git ajouté"
fi

# Pousser vers GitHub
git push -u origin main
echo "✅ Code poussé sur GitHub"

echo ""
echo "ÉTAPE 3: Déploiement sur PythonAnywhere..."
echo "Cette étape doit être faite manuellement sur PythonAnywhere"
echo ""
echo "Instructions manuelles :"
echo "1. Connectez-vous à https://www.pythonanywhere.com/"
echo "2. Allez dans 'Web' → 'Add a new web app'"
echo "3. Choisissez 'Manual configuration'"
echo "4. Sélectionnez 'Django' et Python 3.8+"
echo "5. Domain: $DOMAIN"
echo "6. Application name: ecotrack"
echo ""
echo "ÉTAPE 4: Configuration SSH..."
echo "Une fois l'application créée sur PythonAnywhere :"
echo ""
echo "ssh $PYTHONANYWHERE_USERNAME@ssh.pythonanywhere.com"
echo ""
echo "Puis exécutez ces commandes :"
echo ""
echo "# Aller dans le répertoire web"
echo "cd ~/$DOMAIN"
echo ""
echo "# Supprimer le contenu par défaut"
echo "rm -rf *"
echo ""
echo "# Cloner votre dépôt"
echo "git clone https://github.com/$GITHUB_USERNAME/$REPO_NAME.git ."
echo ""
echo "# Créer l'environnement virtuel"
echo "virtualenv --python=python3.8 venv"
echo "source venv/bin/activate"
echo ""
echo "# Installer les dépendances"
echo "pip install -r requirements.txt"
echo ""
echo "# Créer la base de données"
echo "python manage.py migrate"
echo ""
echo "# Créer superutilisateur"
echo "python manage.py createsuperuser"
echo ""
echo "# Collecter les fichiers statiques"
echo "mkdir staticfiles"
echo "python manage.py collectstatic --noinput"
echo ""
echo "# Redémarrer le serveur via le panel PythonAnywhere"
echo ""
echo "ÉTAPE 5: Vérification"
echo "Votre application sera disponible sur : https://$DOMAIN/"
echo ""
echo "=== FIN DU SCRIPT ==="
