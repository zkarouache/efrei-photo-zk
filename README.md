# Photo Lab on Azure — V1, V2, V3

EFREI · UE3.5 Cloud Infrastructure and DevOps · Azure path · Zakarya Karouache · December 2026

A small photo service built three times on Azure. It receives a picture, makes a thumbnail (colour, then grayscale), stores the original and the thumbnail in private storage, writes a metadata record, and in V3 asks a vision model to describe the picture.

## The three versions

| Version | Runs on | Delivered by | Adds | URL | Report |
|---|---|---|---|---|---|
| V1 | Azure Functions (Flex Consumption) | source zip, remote build | colour thumbnail, private storage, managed identity | https://func-photo-v1-zk-4821-h8fgc9e9fyb3e7gf.italynorth-01.azurewebsites.net/ | [docs/Photo-Lab-V1-Azure.pdf](docs/Photo-Lab-V1-Azure.pdf) |
| V2 | Azure Container Apps | Docker image in a private ACR | grayscale thumbnail, rollback to a previous image | https://ca-photo-v2-zk.purplesky-4d0d0989.italynorth.azurecontainerapps.io/ | [docs/Photo-Lab-V2-Azure.pdf](docs/Photo-Lab-V2-Azure.pdf) |
| V3 | Azure Container Apps | GitHub Actions + OIDC + ARM template | image analysis with Azure OpenAI, tests that gate deployment | https://ca-photo-v3-zk.purplesky-4d0d0989.italynorth.azurecontainerapps.io/ | [docs/Photo-Lab-V3-Azure.pdf](docs/Photo-Lab-V3-Azure.pdf) |

`GET /health` on each URL shows the running version. Photo operations need a lab token (`X-Lab-Token`). The tokens are not in this repository: they are available from me on request.

All three reports in one file, with a cover page and table of contents: [docs/Photo-Lab-Azure-Rapport-Complet.pdf](docs/Photo-Lab-Azure-Rapport-Complet.pdf).

The git history follows the versions: tags [`v1`](../../tree/v1), [`v2`](../../tree/v2) and [`v3`](../../tree/v3). [Pull request #1](../../pull/1) is the red/green exercise: a failing test blocked the deployment, the fixed version was merged and deployed automatically. All pipeline runs are under [Actions](../../actions).

## What persists across releases

| Component | V1 | V2 | V3 |
|---|---|---|---|
| Blob Storage `efreiphotozk4821`, container `photos` | created | reused | reused |
| Cosmos DB `cosmos-photo-zk-4821`, `photolab/photos` | created | reused | reused |
| Container registry `acrphotozk4821` | — | created | reused, one image per commit SHA |
| Runtime identity `id-photo-runtime-zk` | — | created | reused, plus the Azure OpenAI role |
| Compute | Function App | Container App `ca-photo-v2-zk` | separate Container App `ca-photo-v3-zk` |

Pictures and records live outside the compute. A V1 photo was read back through the V2 API; the V3 pipeline updates the same V3 app on every merge without touching the data or the earlier versions.

## Which identity publishes, deploys and runs

| Step | Identity | Rights |
|---|---|---|
| Publish and deploy V3 (GitHub Actions) | `id-photo-ci-zk`, federated with this repository's `lab-azure` environment (OIDC, no secret) | Contributor on the lab resource group, AcrPush on the registry. No data access, no model access. |
| Run V1 | system-assigned identity of the Function App | Storage Blob Data Contributor on `photos`, Cosmos DB Built-in Data Contributor on `photolab/photos` |
| Run V2 and V3 | user-assigned identity `id-photo-runtime-zk` | AcrPull, Storage Blob Data Contributor on `photos`, Cosmos DB Built-in Data Contributor on `photolab/photos`, Cognitive Services OpenAI User on `oai-photo-zk` (V3) |
| Publish V2 by hand | my EFREI account | AcrPush on the registry |

No storage key, Cosmos key or OpenAI key is used by any version.

## Repository layout

```
app/                        FastAPI app, tests (14), sample picture, Dockerfiles, GenAI adapter
infra/azure-v3.json         ARM template: the V3 Container App only, reusing existing resources
tools/deploy_azure.py       ARM deployment called by the pipeline
tools/smoke.py              real cloud check after deployment: health, upload, read back
.github/workflows/azure.yml test on every PR and push; deploy only from main, through OIDC
docs/                       the three reports (PDF)
```

## Run the tests locally

```bash
cd app
python3.12 -m venv .venv && source .venv/bin/activate
python -m pip install -r requirements-dev.txt
python -m pytest -q        # 14 passed
```

Only the synthetic `app/samples/test_picture.png` was used. No tokens, keys or personal data are stored here.
