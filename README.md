# Mini-Projet DevOps — Annuaire de Contacts (Flask + Docker)

**Université Oran 1 – Ahmed Ben Bella** | FSEA – Département Informatique | M1 SI – Matière DevOps (2026-2027)

## Membres de l'équipe

- **Nom et Prénom :** *[À compléter : Ahlam ...]*
- *(Ajouter les autres membres si binôme ou trinôme)*

## Lien vers le dépôt GitHub

- **Dépôt :** [https://github.com/ahlam-o/Mini_Projet_DevOps](https://github.com/ahlam-o/Mini_Projet_DevOps)

> **Note :** Si le dépôt est privé, veillez à ajouter la responsable de matière en tant que collaboratrice dans *Settings → Collaborators*.

---

## Architecture du projet

```text
MiniProjetDevops/
├── .dockerignore           # Fichiers exclus du contexte de build Docker
├── .gitignore              # Fichiers ignorés par Git (.venv, __pycache__, etc.)
├── Dockerfile              # Image Docker Python 3.11-slim pour l'application Flask
├── README.md               # Documentation du projet (partie Docker)
├── app.py                  # Application web Flask (routes /, /ajouter, /supprimer)
├── contacts.csv            # Fichier de persistance des contacts
├── requirements.txt        # Dépendances Python (Flask, pytest)
└── test_app.py             # Suite de 4 tests automatisés Pytest
```

---

## 1. Initialisation et vérification locale

1. Création du dépôt Git sur la branche principale `main` et liaison avec le dépôt distant GitHub.
2. Installation des dépendances et exécution des tests en local :

```bash
pip install -r requirements.txt
pytest -v
```

Les 4 tests de `test_app.py` valident l'affichage de l'accueil (`/`), l'ajout et la persistance CSV (`/ajouter`), la gestion d'un formulaire incomplet (code HTTP `400`) et la suppression d'un contact (`/supprimer/<id>`).

---

## 2. Containerisation avec Docker

Le fichier [`Dockerfile`](Dockerfile) repose sur `python:3.11-slim`, installe les dépendances depuis `requirements.txt`, copie `app.py` et `contacts.csv`, expose le port `5000` et démarre le serveur Flask. Un fichier [`.dockerignore`](.dockerignore) exclut `.git/`, `.venv/`, les caches Python, `README.md` et `test_app.py` du contexte de build.

### Construction de l'image

```bash
docker build -t annuaire-contacts:latest .
```

### Lancement avec volume persistant (`contacts.csv`)

Pour conserver les données après arrêt, suppression et redémarrage du conteneur, le fichier local `contacts.csv` est monté en *bind mount* sur `/app/contacts.csv` :

- **Linux / macOS / Git Bash :**
  ```bash
  docker run -d --name annuaire-contacts -p 5000:5000 -v "$(pwd)/contacts.csv:/app/contacts.csv" annuaire-contacts:latest
  ```
- **Windows PowerShell :**
  ```powershell
  docker run -d --name annuaire-contacts -p 5000:5000 -v "${PWD}\contacts.csv:/app/contacts.csv" annuaire-contacts:latest
  ```

L'application est ensuite accessible sur [http://localhost:5000](http://localhost:5000).

### Vérification de la persistance

1. Ajouter un contact via l'interface web.
2. Arrêter et supprimer le conteneur :
   ```bash
   docker rm -f annuaire-contacts
   ```
3. Relancer un nouveau conteneur avec la même option `-v` : le contact ajouté reste présent dans le tableau et dans `contacts.csv`.
