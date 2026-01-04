# Guide de Déploiement Django sur PythonAnywhere

## Prérequis
- Compte PythonAnywhere (gratuit ou payant)
- Application Django fonctionnelle en local
- Git installé sur votre machine
- Connaissances de base de Git et SSH

## Étape 1: Préparer votre application pour le déploiement

### 1.1 Créer le fichier requirements.txt
```bash
cd "c:/Users/XEPTION/Biblio 2/venv/ecotrack"
pip freeze > requirements.txt
```

### 1.2 Mettre à jour settings.py pour la production
Ajoutez ces lignes dans `ecotrack/settings.py` :

```python
import os

# Configuration pour PythonAnywhere
ALLOWED_HOSTS = ['votre_username.pythonanywhere.com', 'www.votre_username.pythonanywhere.com']

# Configuration de la base de données
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.sqlite3',
        'NAME': os.path.join(BASE_DIR, 'votre_username.db'),
    }
}

# Fichiers statiques
STATIC_URL = '/static/'
STATIC_ROOT = os.path.join(BASE_DIR, 'staticfiles')
```

### 1.3 Créer un fichier .gitignore
Créez un fichier `.gitignore` à la racine du projet :

```
# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
build/
develop-eggs/
dist/
downloads/
eggs/
.eggs/
lib/
lib64/
parts/
sdist/
var/
wheels/
*.egg-info/
.installed.cfg
*.egg

# Django
*.log
local_settings.py
db.sqlite3
db.sqlite3-journal

# Environnement virtuel
venv/
env/
ENV/

# IDE
.vscode/
.idea/
*.swp
*.swo
*~

# OS
.DS_Store
Thumbs.db
```

## Étape 2: Pousser votre code sur GitHub

### 2.1 Créer un dépôt GitHub
1. Allez sur https://github.com et connectez-vous
2. Cliquez sur "New repository"
3. Nommez-le `ecotrack`
4. Choisissez "Public" ou "Private"
5. Ne cochez pas "Add a README file"
6. Cliquez sur "Create repository"

### 2.2 Initialiser Git et pousser le code
```bash
cd "c:/Users/XEPTION/Biblio 2/venv/ecotrack"

# Initialiser Git
git init
git add .
git commit -m "Initial commit - EcoTrack application"

# Connecter au dépôt distant
git remote add origin https://github.com/votre_username/ecotrack.git
git branch -M main

# Pousser le code
git push -u origin main
```

## Étape 3: Configurer PythonAnywhere

### 3.1 Se connecter à PythonAnywhere
1. Allez sur https://www.pythonanywhere.com/
2. Connectez-vous avec votre identifiant
3. Allez dans l'onglet "Web"

### 3.2 Créer une nouvelle application web
1. Cliquez sur "Add a new web app"
2. Choisissez "Manual configuration"
3. Sélectionnez "Django" dans "Web framework"
4. Choisissez la version Python (3.8 ou 3.9)
5. Cliquez sur "Next"

### 3.3 Configurer l'application
1. **Application name**: `ecotrack`
2. **Python version**: Choisissez la même qu'en local
3. **Domain**: Choisissez votre domaine (ex: `votre_username.pythonanywhere.com`)
4. Cliquez sur "Save"

## Étape 4: Déployer l'application

### 4.1 Accéder au serveur via SSH
1. Dans PythonAnywhere, allez dans "Consoles" → "Bash console"
2. OU utilisez un client SSH avec:
   ```bash
   ssh votre_username@ssh.pythonanywhere.com
   ```

### 4.2 Cloner le dépôt sur le serveur
```bash
# Aller dans le répertoire web
cd ~/ecotrack.pythonanywhere.com

# Supprimer le contenu par défaut
rm -rf *

# Cloner votre dépôt
git clone https://github.com/votre_username/ecotrack.git .
```

### 4.3 Créer l'environnement virtuel
```bash
# Créer l'environnement virtuel
virtualenv --python=python3.8 venv

# Activer l'environnement
source venv/bin/activate
```

### 4.4 Installer les dépendances
```bash
# Installer les packages
pip install -r requirements.txt
```

### 4.5 Configurer les variables d'environnement
Créez un fichier `.env` :
```bash
nano .env
```

Ajoutez :
```
SECRET_KEY=votre_secret_key_ici
DEBUG=False
ALLOWED_HOSTS=votre_username.pythonanywhere.com,www.votre_username.pythonanywhere.com
```

### 4.6 Appliquer les migrations
```bash
# Créer les tables de la base de données
python manage.py migrate
```

### 4.7 Créer un superutilisateur
```bash
# Créer un admin pour l'application
python manage.py createsuperuser
```

### 4.8 Collecter les fichiers statiques
```bash
# Créer le répertoire staticfiles
mkdir staticfiles

# Collecter tous les fichiers statiques
python manage.py collectstatic --noinput
```

### 4.9 Configurer le fichier WSGI
PythonAnywhere utilise un fichier WSGI pour lancer Django. Créez :
```bash
nano ~/ecotrack.pythonanywhere.com/wsgi.py
```

Ajoutez ce contenu :
```python
import os
import sys

path = '/home/votre_username/ecotrack.pythonanywhere.com'
if path not in sys.path:
    sys.path.append(path)

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'ecotrack.settings')

from django.core.wsgi import get_wsgi_application
application = get_wsgi_application()
```

### 4.10 Redémarrer le serveur web
1. Retournez sur l'interface PythonAnywhere
2. Allez dans l'onglet "Web"
3. Cliquez sur "Reload" à côté de votre application

## Étape 5: Vérifier le déploiement

### 5.1 Accéder à votre application
Ouvrez votre navigateur et allez sur :
```
https://votre_username.pythonanywhere.com/
```

### 5.2 Vérifier les logs
En cas d'erreur, vérifiez les logs :
1. Allez dans "Web" → "Error logs"
2. Ou via SSH :
   ```bash
   tail -f ~/logs/user_error.log
   ```

## Étape 6: Maintenance et mises à jour

### 6.1 Mettre à jour l'application
Pour faire des mises à jour :
```bash
# SSH sur le serveur
ssh votre_username@ssh.pythonanywhere.com

# Aller dans le répertoire
cd ~/ecotrack.pythonanywhere.com

# Activer l'environnement
source venv/bin/activate

# Tirer les dernières modifications
git pull origin main

# Installer les nouvelles dépendances
pip install -r requirements.txt

# Appliquer les migrations
python manage.py migrate

# Collecter les nouveaux fichiers statiques
python manage.py collectstatic --noinput

# Redémarrer le serveur
```

### 6.2 Sauvegarder la base de données
```bash
# Sauvegarder la base SQLite
cp ~/ecotrack.pythonanywhere.com/votre_username.db ~/backups/ecotrack_$(date +%Y%m%d).db
```

## Dépannage courant

### Erreur 500 - Internal Server Error
1. Vérifiez les logs d'erreurs
2. Assurez-vous que `DEBUG=False` en production
3. Vérifiez que `ALLOWED_HOSTS` contient votre domaine

### Fichiers statiques ne s'affichent pas
1. Vérifiez que `STATIC_ROOT` est correct
2. Exécutez `collectstatic` à nouveau
3. Vérifiez la configuration dans le panel PythonAnywhere

### Base de données inaccessible
1. Vérifiez les permissions du fichier .db
2. Assurez-vous que le chemin dans `DATABASES` est correct

## Conseils de sécurité

1. **Ne jamais** mettre `DEBUG=True` en production
2. **Utilisez** un `SECRET_KEY` fort et unique
3. **Changez** le mot de passe du superutilisateur régulièrement
4. **Sauvegardez** votre base de données périodiquement
5. **Maintenez** Django et les packages à jour

## Coûts PythonAnywhere

- **Compte gratuit** : 1 application web, base SQLite
- **Hacker** : ~$5/mois, plus d'applications, PostgreSQL
- **Web Developer** : ~$12/mois, plus de ressources

## Conclusion

Après ces étapes, votre application EcoTrack sera accessible en ligne sur PythonAnywhere ! N'hésitez pas à consulter la documentation de PythonAnywhere pour plus d'options.

Pour toute question, le support de PythonAnywhere est très réactif et leur documentation est excellente.
