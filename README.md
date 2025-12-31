# Bot Discord Personnel 

Un bot Discord complet et polyvalent pour la gestion d'emploi du temps, musique, citations, météo et bien d'autres fonctionnalités.

##  Table des matières

- [Fonctionnalités](#-fonctionnalités)
- [Installation](#-installation)
- [Configuration](#-configuration)
- [Commandes](#-commandes)
- [Architecture](#-architecture)
- [Développement](#-développement)

##  Fonctionnalités

###  **Emploi du Temps (EDT)**
- Affichage de l'EDT d'aujourd'hui ou pour une date spécifique
- EDT complet de la semaine
- Prochain cours programmé
- EDT de Camille (EDT secondaire)
- **Envoi automatique** quotidien aux channels configurés

###  **Système Musical**
- **Catalogue personnel** : Téléchargement et lecture de musique depuis YouTube
- **Catalogue Ado** : Catalogue séparé de musiques Ado
- **Lecteur interactif** avec :
  -  Pause/Reprise
  -  Passage à la chanson suivante
  -  Arrêt
  -  Barre de progression en temps réel
  -  Interface visuelle avec jaquettes et metadonnées
- **Connexion automatique** au canal vocal

###  **Gestion Académique**
- **Calendriers ICS** : Support des fichiers iCalendar
- **Planning des animes** : Récupération du planning VO/VOSTFR depuis Anime-Sama
- **Affluence BU** : Consultation de l'affluence actuelle de la Bibliothèque Universitaire
- **Stages** : Affichage des prochaines présentations d'entreprise
- **Menu RU** : Menu du jour/jour spécifique du restaurant universitaire

###  **Météo & Climat**
- Météo actuelle à Lens
- Prévisions de pluie pour la journée
- **Envoi automatique** quotidien de la météo

###  **Système de Gestion**
- **Codes** : Stockage et récupération rapide de codes/mots-clés
  - `!code add <nom> <valeur>` : Ajouter
  - `!code get <nom>` : Récupérer
  - `!code list` : Lister tous
  - `!code remove <nom>` : Supprimer
  
- **To-Do List** : Gestion des tâches
  - `!todo add <tâche>` : Ajouter
  - `!todo list` : Afficher (avec statut ✅/❌)
  - `!todo done <id>` : Marquer comme faite
  - `!todo remove <id>` : Supprimer
  
- **Rappels** : Système de rappels temporels
  - `!remind me <temps> <message>` : Ajouter (ex: `10m`, `2h`)
  - `!remind list` : Afficher les rappels
  - `!remind remove <id>` : Supprimer

###  **Contenu Inspirant**
- **Citation du jour** : Citée aléatoire avec traduction FR via API ZenQuotes
- **Fait du jour** : Faits aléatoires traduits automatiquement
- Commande manuelle : `!quote [fr|en]` et `!fact`

###  **Anime & Divertissement**
- **Anime aléatoire** : Affichage d'informations détaillées
  - Titre, synopsis, rank MAL
  - Nombre d'épisodes, statut, date de début
  - Jaquette et lien vers MAL
- **Planning hebdomadaire** : Mise à jour chaque lundi à 10h

###  **Raccourcis & Applications**
- **Outils académiques** :
  - `!moodle` : Ouvre Moodle
  - `!zimbra` : Ouvre Zimbra (webmail)
  
- **Applications** :
  - `!riot` : Lance Riot Client (League of Legends)
  - `!steam` : Lance Steam
  - `!vscode` : Ouvre VS Code sur le projet
  
- **Sites Web** :
  - `!youtube` : YouTube
  - `!twitch` : Twitch
  - `!github` : GitHub
  - `!mon_site` : Mon portfolio personnel
  - `!animesama` : Anime-Sama (avec recherche d'anime)
  - `!open_page` : Nouvelle page vierge

### 🛠️ **Modération & Utilitaires**
- `!clear <nombre>` : Supprime des messages (modérateurs)
- `!coin` : Lance une pièce (pile/face)
- `!ping` : Vérifie que le bot répond
- `!disconnect` : Arrête le bot (propriétaire uniquement)
- `!helpme` : Affiche la liste complète des commandes

##  Installation

### Prérequis
- Python 3.8+
- pip
- FFmpeg installé (pour la musique)
- Chrome/Chromium (pour le scraping du planning anime)

### Dépendances
```bash
pip install discord.py selenium beautifulsoup4 requests ics pytz yt-dlp
```



`

### Calendriers ICS
Placez vos fichiers `.ics` dans le dossier `ics/` :
- `ADECal.ics` : Emploi du temps principal
- `ADECalCamille.ics` : Emploi du temps secondaire
- `StagesCal.ics` : Planning des stages/présentations

###  Fichiers ignorés
Les fichiers suivants sont ignorés du repo (pour la sécurité) :
- `config.py` (tokens sensibles)
- `jsons/` (état local, données persistantes)
- `__pycache__/` (cache Python)

##  Architecture

```
Bot-Discord-Personnel/
├── bot.py                 # Fichier principal
├── config.py             # Configuration (à créer)
├── README.md             # Ce fichier
├── .gitignore            # Fichiers ignorés
│
├── ics/                  # Calendriers ICS
│   ├── ADECal.ics
│   ├── ADECalCamille.ics
│   └── StagesCal.ics
│
├── jsons/                # Données JSON (gitignored)
│   ├── codes.json
│   ├── todos.json
│   ├── reminders.json
│   ├── last_*.json
│   └── music_catalog.json
│
├── music/                # Musiques personnelles
├── data/
│   ├── catalog_ado.json
│   └── music_ado/       # Musiques Ado
│
├── FFMPEG/               # Binaires FFmpeg (windows)
│   ├── bin/
│   ├── include/
│   └── lib/
│
├── gtfs/                 # Données GTFS (transport)
└── lignes/              # Données de lignes de transport
```

##  Développement

### Structure du Code
- **Utilitaires** : Fonctions de chargement/sauvegarde JSON
- **Groupes de Commandes** : Code, To-Do, Rappels
- **Tâches Automatiques** : EDT quotidienne, météo, citations, etc.
- **Lectures de Données** : Calendriers ICS, APIs externes
- **Gestion Audio** : Classe PlayerView pour l'interface de lecture

### Tâches Automatiques (Background Tasks)
- `send_daily_edt()` - EDT quotidienne (10s check)
- `send_daily_edt_camille()` - EDT Camille (10s check)
- `send_daily_temperature()` - Météo (10 min)
- `send_menu_daily_task()` - Menu RU (10 min)
- `send_daily_planning_task()` - Planning anime (10 min)
- `daily_citation_task()` - Citation du jour (10 min)
- `daily_fact_task()` - Fait du jour (10 min)
- `send_weekly_planning()` - Planning hebdo (chaque lundi 10h)
- `check_reminders()` - Vérification des rappels (30s)

### APIs Utilisées
- **Discord.py** : Bot Framework
- **ZenQuotes** : Citations
- **uselessfacts.jsph.pl** : Faits aléatoires
- **LibreTranslate** : Traduction (français)
- **MyMemory API** : Traduction (fallback)
- **OpenMeteo** : Météo (API gratuite, sans clé)
- **Jikan API v4** : Informations anime
- **CROUS Lille** : Menu du restaurant universitaire (scraping)
- **Anime-Sama** : Planning anime (scraping Selenium)

### Lancer le Bot
```bash
python bot.py
```

Le bot se connectera automatiquement à Discord et lancera toutes les tâches en arrière-plan.

