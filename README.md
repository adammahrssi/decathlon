# Décathlon – Assistant d’entraînement interactif

Application web qui combine une interface Next.js/Tailwind (frontend) et une API Flask/OpenCV (backend) pour analyser des mouvements (squat, jumping jacks, yoga) à partir des images de la caméra et afficher des instructions personnalisées.

## Prérequis
- Node.js 18+ et npm
- Python 3.10+ et `pip`
- Caméra accessible par le navigateur pour tester l’analyse des mouvements

## Installation
1) Cloner le dépôt puis se placer à la racine.
2) Installer les dépendances frontend :
   ```bash
   cd frontend
   npm install
   ```
3) Installer les dépendances backend (exécuter depuis `backend/`) :
   ```bash
   cd ../backend
   python -m venv .venv
   .venv/Scripts/activate  # Windows PowerShell
   pip install flask flask-cors opencv-python-headless numpy
   ```
   > Si vous voulez l’affichage OpenCV sur serveur local, utilisez `opencv-python` à la place de la version headless.

## Lancer le projet
Dans deux terminaux distincts :
1) Backend Flask (port 5000) :
   ```bash
   cd backend
   .venv/Scripts/activate
   python app.py
   ```
2) Frontend Next.js (port 3000) :
   ```bash
   cd frontend
   npm run dev
   ```
3) Ouvrir l’application : <http://localhost:3000>

## Lien direct vers la page fonctionnelle
- Local : <http://localhost:3000>
- Adaptez l’URL si vous déployez le frontend (ex. Vercel) et le backend (ex. Render/railway) ; mettez à jour les appels API si l’URL change.

## Commentaires sur la réalisation
- Choix techniques : Next.js 16 + Tailwind pour un UI réactif, Radix UI pour les composants, Flask pour une API simple et rapide à itérer, OpenCV + NumPy pour le traitement d’images, CORS activé pour relier front/back durant le dev.
- Architecture : le frontend envoie les frames caméra aux endpoints Flask (`/api/analyze/...`), qui renvoient des images annotées/base64 et des infos de posture.
- Difficultés : gestion des performances en temps réel côté navigateur (capture/encodage), stabilité des dépendances OpenCV sous Windows, calibration des repères de posture pour limiter les faux positifs.
- Pistes d’amélioration : ajout de modèles MediaPipe/MoveNet pour une détection plus robuste, sécuriser l’upload (limite de taille/mime), gérer la configuration des URLs d’API via variables d’environnement Next.js.
