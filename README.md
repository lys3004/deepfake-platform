# Deepfake Detection Platform

Plateforme web de detection de contenus deepfake pour les images, les videos et les fichiers audio.

## Structure

- `frontend/` : interface React, Vite et Tailwind CSS.
- `backend/` : API FastAPI, base PostgreSQL et modeles de detection.
- `backend/app/` : authentification, gestion des medias et services d'analyse.
- `backend/app/ml/` : inference pour les images et les videos.
- `backend/audio_detection/` : detecteur audio de cross-attacks.
- `backend/audio_detection_v2/` : detecteur audio attack-agnostic.

## Prerequis

- Python 3.11 ou 3.12
- Node.js 20 ou plus recent
- PostgreSQL

## Configuration du backend

```powershell
cd backend
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
```

Modifiez `.env` avec vos valeurs locales :

```dotenv
DATABASE_URL=postgresql://postgres:VOTRE_MOT_DE_PASSE@localhost:5432/deepfake_db
SECRET_KEY=UNE_CLE_SECRETE_LONGUE_ET_ALEATOIRE
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=60
```

Lancez l'API :

```powershell
uvicorn app.main:app --reload
```

La documentation Swagger est disponible sur `http://127.0.0.1:8000/docs`.

## Configuration du frontend

```powershell
cd frontend
npm install
npm run dev
```

Le frontend est accessible par defaut sur `http://localhost:5173`.

## Modeles

Les poids des modeles sont conserves dans le depot. Ils sont charges par les services d'inference backend. Les dossiers locaux et les fichiers generes ne doivent pas etre commits :

- environnements virtuels ;
- `node_modules/` et dossiers de build ;
- fichiers `.env` ;
- fichiers uploades ;
- caches Python et fichiers temporaires.

## Licence

Ce projet est distribue sous une [licence personnalisee d'utilisation non commerciale](LICENSE).
La copie, l'execution et l'utilisation personnelle ou academique sont autorisees.
Toute vente, utilisation commerciale ou distribution sous un autre nom est interdite
sans autorisation ecrite de lys3004.
