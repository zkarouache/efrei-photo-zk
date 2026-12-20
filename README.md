# Photo Lab sur Azure

EFREI · UE3.5 Cloud Infrastructure and DevOps · parcours Azure · Zakarya Karouache · décembre 2026

J'ai construit le même service photo en trois versions sur Azure. Le rapport complet est ici : [docs/Photo-Lab-Azure-Zakarya-Karouache.pdf](docs/Photo-Lab-Azure-Zakarya-Karouache.pdf).

| Version | Ce que j'ai fait | Adresse |
|---|---|---|
| V1 | Azure Functions, stockage privé, identité managée | https://func-photo-v1-zk-4821-h8fgc9e9fyb3e7gf.italynorth-01.azurewebsites.net/ |
| V2 | image Docker sur Container Apps, niveaux de gris, retour en arrière | https://ca-photo-v2-zk.purplesky-4d0d0989.italynorth.azurecontainerapps.io/ |
| V3 | déploiement par GitHub Actions (OIDC + ARM), analyse par Azure OpenAI | https://ca-photo-v3-zk.purplesky-4d0d0989.italynorth.azurecontainerapps.io/ |

Chaque adresse répond sur `/health` sans jeton. Envoyer ou lire une photo demande le jeton de lab, comme le prévoit le guide. Je ne le mets pas dans le dépôt : je le donne sur demande.

## Où trouver quoi

- Les versions dans l'historique : tags [`v1`](../../tree/v1), [`v2`](../../tree/v2), [`v3`](../../tree/v3).
- Le test qui bloque le déploiement : [PR #1](../../pull/1) et les exécutions dans [Actions](../../actions).
- `app/` : l'application, ses 14 tests et les Dockerfiles.
- `infra/azure-v3.json` : le modèle ARM de la V3.
- `.github/workflows/azure.yml` : le pipeline.

## Ce qui persiste et qui fait quoi

Le stockage et Cosmos DB sont créés en V1 puis réutilisés par la V2 et la V3. Le calcul change à chaque version sans toucher aux données.

GitHub publie et déploie la V3 avec l'identité `id-photo-ci-zk`, connectée par OIDC, sans secret. L'application tourne avec `id-photo-runtime-zk`, qui lit les données et appelle le modèle. Aucune des deux n'a les droits de l'autre, et aucune version n'utilise de clé.

## Lancer les tests

```bash
cd app
python3.12 -m venv .venv && source .venv/bin/activate
python -m pip install -r requirements-dev.txt
python -m pytest -q
```
