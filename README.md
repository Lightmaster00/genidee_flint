# Genidee Flint — MVP Plateforme de Maturation et Standardisation de Projets

MVP du cahier des charges **« Plateforme de maturation et standardisation de projets »**.

## Vision

Transformer une idée brute en un **dossier de projet structuré, cohérent et exploitable** (humain ou IA).

## Stack MVP

- **Backend** : FastAPI + SQLAlchemy (SQLite) + Pydantic
- **Frontend** : React 18 + Vite
- **IA** : génération déterministe de spécifications (brouillon IA) — à remplacer par un LLM plus tard

## Démarrage

### Backend

```bash
python -m venv .venv
source .venv/bin/activate
pip install fastapi "uvicorn[standard]" pydantic sqlalchemy reportlab python-multipart
uvicorn app.main:app --host 127.0.0.1 --port 8000
```

### Frontend

```bash
npm install
npm run dev
```

Le frontend proxy `/api` vers `http://127.0.0.1:8000`.

## Fonctionnalités MVP livrées

- Compte utilisateur + authentification (PBKDF2, sessions)
- Création de projet avec module (Application / Logiciel, Jeu Vidéo, DIY / Fabrication, Audiovisuel)
- Analyse basique du brief et initialisation de l’arbre de maturation
- Questionnement adaptatif (1 à 3 questions par palier)
- Pondération des piliers : intention, contraintes, structure, risques, spécifications
- Marquage : `Draft`, `Validé Humain`, `Complété IA`, `À Arbitrer`
- Détection d’incohérences basiques (budget / délai / complexité)
- Génération de spécifications IA (User stories, Game Design Document, BOM…)
- Exports : Markdown, JSON, PDF
- Partage par lien (`/s/{token}`) + commentaires
- Espace B2B minimal (spaces / projets clients)

## API principales

- `POST /api/auth/register`, `POST /api/auth/login`, `GET /api/auth/me`
- `GET /api/projects`, `POST /api/projects`, `GET /api/projects/{id}`, `DELETE /api/projects/{id}`
- `GET /api/projects/{id}/maturity`, `GET /api/projects/{id}/next`
- `POST /api/projects/{id}/answers`, `POST /api/projects/{id}/generate`, `POST /api/projects/{id}/share`
- `GET /api/projects/{id}/export?format=markdown|json|pdf`
- `GET /api/share/{token}`, `POST /api/share/{token}/comments`
