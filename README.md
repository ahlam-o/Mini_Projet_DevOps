# Mini-Projet DevOps — Annuaire de Contacts (Flask + Docker + GitHub Actions)

**Université Oran 1 – Ahmed Ben Bella** | FSEA – Département Informatique | M1 SI – Matière DevOps (2026-2027)

## Membres de l'équipe

- **Nom et Prénom :** *[À compléter : Ahlam ...]*
- *(Ajouter les autres membres si binôme ou trinôme)*

## Lien vers le dépôt GitHub

- **Dépôt :** [https://github.com/ahlam-o/Mini_Projet_DevOps](https://github.com/ahlam-o/Mini_Projet_DevOps)
- **Image GHCR :** `ghcr.io/ahlam-o/mini_projet_devops:latest`

> **Note :** Si le dépôt est privé, veillez à ajouter la responsable de matière en tant que collaboratrice dans *Settings → Collaborators*.

---

## Architecture du projet

```text
MiniProjetDevops/
├── .github/
│   └── workflows/
│       └── ci-cd.yml       # Pipeline CI/CD GitHub Actions (Build, Test, Deploy)
├── .dockerignore           # Fichiers exclus du contexte de build Docker
├── .gitignore              # Fichiers ignorés par Git (.venv, __pycache__, etc.)
├── Dockerfile              # Image Docker Python 3.11-slim pour l'application Flask
├── README.md               # Rapport du mini-projet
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

Le fichier [`Dockerfile`](Dockerfile) repose sur `python:3.11-slim`, installe les dépendances depuis `requirements.txt`, copie `app.py` et `contacts.csv`, expose le port `5000` et démarre le serveur Flask. Un fichier [`.dockerignore`](.dockerignore) exclut `.git/`, `.venv/`, les caches et les fichiers de documentation du contexte de build.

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

---

## 3. Pipeline CI/CD (GitHub Actions + GHCR)

Le workflow [`.github/workflows/ci-cd.yml`](.github/workflows/ci-cd.yml) est déclenché automatiquement à chaque `push` sur la branche `main` (et manuellement via `workflow_dispatch`). Il s'exécute en **3 étapes séquentielles** sur `ubuntu-latest` :

1. **`build` (Build & Package)** :
   - Récupération du code (`actions/checkout@v4`).
   - Normalisation en minuscules du nom de l'image GHCR (`ghcr.io/ahlam-o/mini_projet_devops`).
   - Authentification à GHCR via `GITHUB_TOKEN` (permission `packages: write`).
   - Construction de l'image Docker et publication sur GHCR avec les tags `:latest` et `:${{ github.sha }}`.
2. **`test` (`needs: build`)** :
   - Configuration de Python 3.11, installation de `requirements.txt` et exécution automatique de `pytest -v`.
3. **`deploy` (`needs: [build, test]`)** :
   - Récupération (`docker pull`) de l'image publiée dans GHCR.
   - Démarrage du conteneur avec montage du volume `-v "${{ github.workspace }}/contacts.csv:/app/contacts.csv"` sur le port `5000`.
   - Vérification automatique par `curl` que l'application répond sur `http://localhost:5000`, puis test d'ajout d'un contact et contrôle de sa persistance dans le fichier `contacts.csv` monté.

---

## 4. Captures d'écran (preuves d'exécution)

> *Après avoir effectué `git push -u origin main`, ajoutez vos captures d'écran dans un dossier `docs/` (ou directement ici) et remplacez les blocs ci-dessous.*

1. **Succès du pipeline CI/CD (3 étapes en vert : Build, Test, Deploy) :**
   - *Capture GitHub Actions (`Actions` → `CI/CD Pipeline`) à insérer ici.*
2. **Publication de l'image dans le registre GHCR :**
   - *Capture GitHub Packages (`Packages` → `mini_projet_devops`) à insérer ici.*

---

## 5. Difficultés rencontrées et solutions apportées

| Difficulté rencontrée | Solution apportée |
| :--- | :--- |
| **Casse du nom d'image dans GHCR** : le nom du dépôt `Mini_Projet_DevOps` contient des majuscules, ce qui provoque une erreur Docker/GHCR (*repository name must be lowercase*). | Conversion automatique de `GITHUB_REPOSITORY` en minuscules (`${GITHUB_REPOSITORY,,}`) dans l'étape `build` avant la construction et le push de l'image. |
| **Droits de publication sur GHCR** : par défaut, `GITHUB_TOKEN` n'a pas toujours les droits d'écriture sur les packages du dépôt. | Ajout explicite du bloc `permissions: { contents: read, packages: write }` dans `.github/workflows/ci-cd.yml`. |
| **Montage du volume `contacts.csv` sous Docker** : si le fichier hôte n'existe pas au moment du `docker run -v .../contacts.csv:/app/contacts.csv`, Docker crée un répertoire à la place du fichier, causant une `IsADirectoryError` dans Flask. | Checkout du dépôt dans le job `deploy` afin que `contacts.csv` existe déjà comme fichier sur l'hôte avant le montage du volume. |
| **Vérification immédiate après `docker run -d`** : un appel `curl` lancé juste après le démarrage du conteneur peut échouer avant que Flask ne soit prêt à écouter sur le port `5000`. | Mise en place d'une boucle d'attente avec tentatives successives (`curl` toutes les 2 secondes jusqu'à 15 essais) et affichage de `docker logs` en cas d'échec. |
