# Pratique Docker : conteneuriser une application

Cours d'introduction au cloud, M1 Informatique.

Ce dépôt contient une petite API FastAPI qui compte les visites dans une base
PostgreSQL. Votre travail : la conteneuriser avec Docker, puis l'assembler avec
sa base de données grâce à Docker Compose.

## Objectif

Obtenir une API et sa base PostgreSQL qui démarrent avec **une seule commande**,
avec des données qui **survivent à un redémarrage**.

```
curl localhost:8000  ->  [ conteneur api ]  ->  [ conteneur db ]  ->  volume db-data
```

## Contenu du dépôt

| Fichier | Rôle |
| --- | --- |
| `main.py` | L'API : chaque `GET /` ajoute une visite en base et renvoie le total |
| `requirements.txt` | Dépendances Python (versions figées) |

L'API lit l'adresse de la base dans la variable d'environnement `DATABASE_URL`,
par exemple `postgresql://utilisateur:motdepasse@hote:5432/nom_base`.

## Prérequis

- Docker installé (`docker --version` et `docker compose version` fonctionnent)
- Une ligne de commande

## Ce que vous devez écrire

Trois fichiers à la racine du dépôt :

- `Dockerfile` : construit l'image de l'API
- `.dockerignore` : exclut de l'image ce qui n'a rien à y faire
- `compose.yaml` : décrit les deux services (`api` et `db`) et le volume

## Étapes

1. **Récupérer le code**
   ```bash
   git clone https://github.com/Noubissie237/inf4107-practice-docker.git
   cd inf4107-practice-docker
   ```
2. **Écrire le Dockerfile** 
3. **Écrire `compose.yaml`** avec les services `api` et `db`, puis :
   `docker compose up -d --build`
4. **Vérifier** : `curl http://localhost:8000/` renvoie `visites : 1`, puis `2`
   à l'appel suivant.
5. **Prouver la persistance** :
   - `docker compose down` puis `docker compose up -d` : le compteur continue.
   - `docker compose down -v` puis `docker compose up -d` : le compteur repart à 1.

## Questions à vous poser

- Pourquoi l'API joint-elle la base avec le nom `db` et non `localhost` ?
- Après une modification de `main.py`, faut-il reconstruire l'image ?
- Pourquoi le port de PostgreSQL n'est-il pas publié vers l'extérieur ?

## Pour aller plus loin

- Ajouter un service `adminer` (port 8081) pour consulter la base dans le navigateur.
- Sortir le mot de passe de `compose.yaml` vers un fichier `.env`.
- Pousser votre image sur Docker Hub (`docker tag`, `docker push`).

## Commandes utiles

```bash
docker compose ps                # état des services
docker compose logs -f api       # suivre les logs de l'API
docker compose exec db sh        # ouvrir un shell dans le conteneur db
docker compose down              # arrêter (les données restent)
docker compose down -v           # arrêter et supprimer les données
```

## Pièges fréquents

- L'application doit écouter sur `0.0.0.0` dans le conteneur, pas sur `127.0.0.1`.
- Sans publication de port (`-p` ou `ports:`), l'API n'est pas joignable depuis votre machine.
- Dans Compose, les services se joignent par leur **nom de service**.
