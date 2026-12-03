# Pratique Kubernetes : déployer notes-api

Vous allez déployer une application FastAPI avec sa base PostgreSQL sur un cluster minikube. Chaque étape se vérifie avec `kubectl get pods`.

## Contenu du dossier

```
tp-kubernetes/
  app/    main.py, requirements.txt, Dockerfile   (l'application)
  k8s/    secret.yaml, postgres.yaml, deployment.yaml, service.yaml
```

## Avant de commencer

Le cluster doit tourner. Vérifier :

```
minikube status
```

Si le cluster est arrêté :

```
minikube start --driver=<nom_du_driver>
```

Télécharger l'image de la base à l'avance :

```
minikube image pull postgres:16
```

## 1. Construire l'image de l'application

Dans le dossier `app` :

```
minikube image build -t notes-api:1.0 .
```

Vérifier que l'image est dans le cluster :

```
minikube image ls
```

La liste doit contenir `notes-api:1.0`.

## 2. Créer le Secret

Dans le dossier `k8s` :

```
kubectl apply -f secret.yaml
```

Il contient le mot de passe et l'adresse de la base.

## 3. Déployer la base de données

```
kubectl apply -f postgres.yaml
kubectl get pods
```

Attendre que le Pod `postgres-...` soit en `Running`.

## 4. Déployer l'application

```
kubectl apply -f deployment.yaml
kubectl apply -f service.yaml
kubectl get deployments,services
kubectl get pods
```

Trois Pods `notes-api-...` doivent passer en `Running`.

## 5. Tester l'application

Le Service est interne au cluster. Pour l'atteindre depuis votre machine, ouvrir un second terminal et lancer :

```
kubectl port-forward service/notes-api 8080:80
```

Ouvrir ensuite http://localhost:8080 dans le navigateur. La réponse ressemble à :

```
{"message":"Bonjour depuis un conteneur","visites":1}
```

Actualiser la page : le compteur de visites augmente. Laisser ce terminal ouvert.

## 6. Expériences

### a. Le Pod supprimé est remplacé

Dans un terminal, suivre les Pods :

```
kubectl get pods --watch
```

Dans un autre, supprimer un Pod de l'application (copier un nom dans la liste) :

```
kubectl delete pod notes-api-xxxxx-yyyyy
```

Un nouveau Pod apparaît tout de suite. Le Deployment ramène le nombre de réplicas à 3.

### b. Changer le nombre de réplicas

```
kubectl scale deployment notes-api --replicas=5
kubectl get pods
```

Puis revenir à 3 :

```
kubectl scale deployment notes-api --replicas=3
```

### c. Mise à jour progressive

Dans `app/main.py`, changer le message : remplacer `Bonjour depuis un conteneur` par `Bonjour depuis Kubernetes`. Construire une version 2.0 :

```
minikube image build -t notes-api:2.0 .
```

Lancer la mise à jour :

```
kubectl set image deployment/notes-api notes-api=notes-api:2.0
kubectl rollout status deployment/notes-api
```

Relancer la commande `port-forward` (elle était liée à un ancien Pod), puis actualiser la page : le nouveau message s'affiche.

### d. Retour arrière

```
kubectl rollout undo deployment/notes-api
```

Relancer `port-forward` : l'ancien message est de retour.

### e. Les données ne sont pas persistantes

```
kubectl delete pod postgres-xxxxx-yyyyy
```

Le Pod est recréé, mais sa base est vide : l'application renvoie une erreur, car la table des visites n'existe plus. Pour la recréer, redémarrer l'application :

```
kubectl rollout restart deployment notes-api
```

Cet exercice montre pourquoi une base de données a besoin d'un volume persistant.

### f. Namespaces (bonus)

```
kubectl create namespace dev
kubectl apply -f secret.yaml -n dev
kubectl apply -f postgres.yaml -n dev
kubectl apply -f deployment.yaml -f service.yaml -n dev
kubectl get pods -A
```

Les Pods apparaissent dans le namespace `dev`, séparés de ceux du namespace `default`.

## 7. Nettoyage

```
kubectl delete -f service.yaml -f deployment.yaml -f postgres.yaml -f secret.yaml
```

Pour arrêter le cluster : `minikube stop`.

## En cas de problème

| Symptôme | Cause probable et action |
|---|---|
| `ErrImagePull` ou `ImagePullBackOff` sur notes-api | L'image n'est pas dans le cluster. Lancer `minikube image ls` et refaire l'étape 1 |
| `CrashLoopBackOff` sur notes-api pendant quelques secondes | Normal si la base n'est pas encore prête : l'application redémarre jusqu'à ce qu'elle réussisse. Voir `kubectl logs nom-du-pod` |
| Pod en `Pending` | Le cluster manque de ressources. Vérifier `minikube status` et `kubectl describe pod nom-du-pod` |
| `port-forward` : port déjà utilisé | Choisir un autre port local, par exemple `8081:80` |
| Page qui ne répond plus après une mise à jour | Relancer la commande `port-forward` |

Commandes utiles pour comprendre une erreur : `kubectl describe pod nom-du-pod` et `kubectl logs nom-du-pod`.
