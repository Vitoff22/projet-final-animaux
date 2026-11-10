# Bot Discord - Animaux de la savane

Projet individuel B2A : un bot Python pour découvrir les animaux, répondre à un quiz et conserver ses scores et ses favoris.

## Fonctionnalités

- Fiches illustrées des animaux et découverte aléatoire.
- Quiz de 7 questions mélangées, sans répétition dans une partie.
- Bouton pour passer à la question suivante et bilan final.
- 10 points par bonne réponse, sauvegardés en JSON.
- Classement des cinq meilleurs joueurs.
- Favoris personnels sauvegardés en JSON.
- Réponses présentées dans des embeds Discord.

## Commandes

| Commande | Utilisation |
| --- | --- |
| `/salut` | Recevoir un message de bienvenue. |
| `/animaux` | Consulter les animaux disponibles. |
| `/animal nom:lion` | Afficher la fiche et la photo d'un animal. |
| `/animal_aleatoire` | Découvrir un animal au hasard. |
| `/quiz` | Lancer une partie, puis utiliser le bouton suivant. |
| `/score` | Consulter ses points. |
| `/classement` | Afficher les cinq meilleurs scores. |
| `/favoris` | Consulter ses favoris. |
| `/favoris nom:lion` | Ajouter le lion aux favoris, ou le retirer s'il y figure déjà. |
| `/aide` | Afficher l'aide du bot. |

## Installation

Il faut Python 3.10 ou plus récent, un compte Discord et un bot créé dans le portail développeur Discord.

Depuis la racine du projet :

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
if (!(Test-Path main/.env)) { Copy-Item main/.env.example main/.env }
```

Si `main/.env` existe déjà, conserve sa configuration. Renseigne dans ce fichier :

- `DISCORD_TOKEN` : le token de ton propre bot.
- `PYTHON_ENV=development` : synchronisation des commandes avec ton serveur de test.
- `DEV_GUILD_ID` : l'identifiant numérique de ce serveur.

Dans les paramètres du bot Discord, active **Message Content Intent**, utilisé par la configuration actuelle. Invite le bot sur le serveur avec les scopes `bot` et `applications.commands` et les permissions pour voir le salon, envoyer des messages, intégrer des liens et joindre des fichiers.

## Lancement

```powershell
.\.venv\Scripts\python.exe main/main.py
```

Le terminal confirme la connexion et la synchronisation des commandes. Utilise ensuite `/aide` dans le serveur Discord.

Pour une synchronisation globale, utilise `PYTHON_ENV=production` dans `main/.env` ; l'affichage des commandes peut prendre plus de temps.

## Organisation

```text
main/
  main.py       Commandes, embeds et déroulement du quiz
  animals.py    Catalogue des animaux
  quiz.py       Questions et vérification des réponses
  scores.py     Lecture et sauvegarde des scores
  bonus.py      Commande des favoris
  picture/      Images des animaux
requirements.txt
```

Les scores et les favoris sont créés localement lors de leur première sauvegarde. Ils restent disponibles après un redémarrage. Le token, les données des joueurs et les caches sont exclus de Git.

## Démonstration conseillée

Présenter `/aide`, `/animaux`, une fiche illustrée, le quiz, le score, le classement et l'ajout ou le retrait d'un favori. Redémarrer le bot pour montrer que les données sont conservées.
