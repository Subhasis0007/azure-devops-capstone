# Azure DevOps Capstone — Orders API on AKS

A personal, working capstone project by **Subhasis Nanda** demonstrating an end-to-end Azure DevOps delivery chain: code -> tests -> container -> CI/CD -> Kubernetes (AKS) -> GitOps -> monitoring, with infrastructure as code. Built as a learning/portfolio project (not production client work) while upskilling for Azure DevOps roles; AZ-400 certified.

## Architecture
```mermaid
flowchart LR
  Dev[Developer] --> GH[GitHub repo]
  GH --> GHA[GitHub Actions / Azure DevOps YAML]
  GHA --> Test[Unit tests]
  Test --> Docker[Docker build + Trivy scan]
  Docker --> ACR[Azure Container Registry]
  TF[Terraform] --> AKS[AKS cluster]
  TF --> ACR
  TF --> KV[Key Vault]
  TF --> LAW[Log Analytics]
  ACR --> AKS
  GHA -->|Helm upgrade| AKS
  GH -->|GitOps sync| Argo[Argo CD] --> AKS
  AKS --> Prom[Prometheus / Grafana]
  AKS --> LAW
```

## What each part demonstrates
| Area | In this repo |
|---|---|
| App + tests | `app/main.py` stdlib API (`/health`, `/ready`, `/api/orders`), `tests/` unittest suite |
| Containers | Multi-stage non-root `Dockerfile`, healthcheck, `docker-compose.yml` |
| Kubernetes | `k8s/` namespace, deployment (probes, limits, securityContext), service, ingress, configmap, secret example, HPA |
| Helm | `helm/orders-api/` chart with values for image, ingress, autoscaling |
| Terraform (Azure) | `terraform/` RG, ACR, AKS, Log Analytics, Key Vault, managed identity, RBAC role assignments, remote backend example |
| CI/CD | `.github/workflows/ci-cd.yml` (test, build, Trivy, push ACR, Helm deploy AKS) and `azure-pipelines.yml` equivalent |
| GitOps | `gitops/argocd-application.yaml` Argo CD app with automated prune/self-heal |
| Monitoring | `monitoring/` ServiceMonitor, PrometheusRule alerts, PromQL + Azure Monitor/KQL notes |

## Run locally
```bash
python -m unittest discover -s tests -v
python app/main.py            # http://localhost:8080/health
# or
docker compose up --build     # http://localhost:8080/api/orders
```

## Deploy to Azure (summary)
```bash
cd terraform && terraform init && terraform apply   # creates RG, ACR, AKS, Key Vault, Log Analytics
az acr login --name <acr>
docker build -t <acr>.azurecr.io/orders-api:1.0.0 . && docker push <acr>.azurecr.io/orders-api:1.0.0
az aks get-credentials --resource-group rg-orders-dev --name aks-orders-dev
helm upgrade --install orders-api helm/orders-api -n orders --create-namespace --set image.repository=<acr>.azurecr.io/orders-api --set image.tag=1.0.0
kubectl -n orders get pods,svc,ingress,hpa
```
Or let CI/CD do it: push to `main` (GitHub Actions / Azure Pipelines), or sync via Argo CD.

## Interview talking points
- Why probes + resource limits + HPA: safe rollouts, bin-packing, autoscaling on CPU.
- Identity over secrets: AKS kubelet identity gets AcrPull; workload identity + Key Vault RBAC instead of stored passwords.
- Two delivery paths: push-based CI/CD (Helm from pipeline) vs pull-based GitOps (Argo CD self-heal/prune), and when to prefer each.
- Observability: Prometheus/Grafana in-cluster plus Azure Monitor/Log Analytics (KQL) for platform logs and alerts.
- Security: non-root container, read-only root FS, dropped capabilities, image scanning with Trivy, no real secrets in Git.
