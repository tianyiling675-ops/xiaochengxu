# Production Deployment Runbook

This project does not require WeChat Cloud Development database or cloud functions for the MVP. The recommended miniapp production path is WeChat CloudBase Cloud Run / 云托管, called through `wx.cloud.callContainer`.

Current CloudBase environment:

```text
env: cloud1-d1gy4lawxfafffe9a
service: vedic-chart-api
```

The miniapp production config in `apps/wechat-miniapp/config/api.ts` uses:

```ts
ACTIVE_API_ENV = "production"
ACTIVE_API_TRANSPORT = "cloud-container"
CLOUD_ENV_ID = "cloud1-d1gy4lawxfafffe9a"
CLOUD_CONTAINER_SERVICE = "vedic-chart-api"
```

When using cloud container calls, the miniapp does not request `127.0.0.1` or `api.example.com`.

## WeChat CloudBase Cloud Run

Create a Cloud Run / 云托管 service named:

```text
vedic-chart-api
```

Use this repository root as build context and this Dockerfile:

```text
services/chart-api/Dockerfile
```

Container port:

```text
8000
```

After deployment, test in the cloud console:

```text
/api/v1/health
```

Expected shape:

```json
{
  "ok": true,
  "calculator": {
    "available": true
  },
  "locationCatalog": {
    "available": true
  }
}
```

## Traditional HTTPS Deployment

The following section is only for deploying to your own HTTPS domain instead of CloudBase.

Recommended shape:

```text
WeChat Mini Program
  -> https://api.example.com/api/v1
  -> Nginx HTTPS reverse proxy
  -> Docker container: FastAPI chart-api on 127.0.0.1:8000
  -> vendor/vedic-calculator
```

## 1. Prerequisites

- A domain name, for example `api.example.com`.
- ICP filing if the domain/server is hosted in mainland China.
- A Linux server with Docker and Docker Compose.
- HTTPS certificate for the API domain.
- WeChat miniapp request legal domain configured for the API origin.
- License review completed before monetization or public release.

Suggested first server size:

```text
2 vCPU / 4 GB RAM
Ubuntu 22.04 or 24.04
Docker Engine + Compose plugin
```

The calculator can take more than 10 seconds per request, so keep it as a long-running API service rather than a short-lived cloud function.

## 2. Prepare Environment

On the server:

```bash
git clone <your-repo-url> vedic-chart-miniapp
cd vedic-chart-miniapp
cp .env.example .env
```

Edit `.env`:

```bash
CHART_API_VERSION=0.1.0
CHART_API_CALCULATOR_COMMIT=64691ead9f29e9d0c2248b6459a37f3963c38883
PUBLIC_API_ORIGIN=https://api.example.com
```

Do not commit `.env`.

## 3. Build And Start API

```bash
docker compose -f docker-compose.prod.yml up -d --build
docker compose -f docker-compose.prod.yml ps
docker compose -f docker-compose.prod.yml logs -f chart-api
```

The production image installs `services/chart-api/requirements.txt`. Test-only packages live in `services/chart-api/requirements-dev.txt`.

Local server health check:

```bash
curl http://127.0.0.1:8000/api/v1/health
```

Expected shape:

```json
{
  "ok": true,
  "calculator": {
    "available": true
  },
  "locationCatalog": {
    "available": true
  }
}
```

## 4. Configure Nginx HTTPS

Copy `deploy/nginx/vedic-chart-api.conf` to your Nginx sites directory and replace `api.example.com` with the real domain.

Example:

```bash
sudo cp deploy/nginx/vedic-chart-api.conf /etc/nginx/sites-available/vedic-chart-api.conf
sudo sed -i 's/api.example.com/api.yourdomain.com/g' /etc/nginx/sites-available/vedic-chart-api.conf
sudo ln -s /etc/nginx/sites-available/vedic-chart-api.conf /etc/nginx/sites-enabled/vedic-chart-api.conf
sudo nginx -t
sudo systemctl reload nginx
```

After certificate setup, public health check:

```bash
curl https://api.yourdomain.com/api/v1/health
```

Important Nginx settings in the template:

- `proxy_read_timeout 75s` because chart calculation may take more than 10 seconds.
- Only `/api/v1/` is proxied.
- The Docker service is bound to `127.0.0.1:8000`, so it is not exposed directly to the internet.

## 5. Configure Miniapp Production API

Edit `apps/wechat-miniapp/config/api.ts`:

```ts
export const ACTIVE_API_ENV: ApiEnvironment = "production";

export const API_BASE_URLS: Record<ApiEnvironment, string> = {
  devtools: "http://127.0.0.1:8000/api/v1",
  device: "http://<your-lan-ip>:8000/api/v1",
  production: "https://api.yourdomain.com/api/v1"
};
```

Run before upload:

```powershell
powershell -ExecutionPolicy Bypass -File .\tools\check_release_readiness.ps1
```

The check fails if:

- `ACTIVE_API_ENV` is still `devtools` or `device`.
- the production URL still uses `api.example.com`.
- the production URL is not HTTPS.

## 6. Configure WeChat Miniapp

In WeChat public platform:

```text
开发管理 -> 开发设置 -> 服务器域名 -> request 合法域名
```

Add only the origin:

```text
https://api.yourdomain.com
```

Then upload in WeChat DevTools and submit for review.

## 7. Privacy And Compliance Checklist

Before submitting:

- Privacy policy states birth date, exact birth time, and selected location anchor are used only for chart calculation.
- Privacy policy states the server does not store chart history in MVP.
- Result page must not contain AI interpretation, prediction, relationship/career analysis, rectification, or paid claims.
- Location catalog excludes Taiwan and overseas cities per MVP scope.
- Production API logs do not log full birth date + birth time + coordinates together.
- License review is complete for `vedic-astro-skills`, Swiss Ephemeris, PyJHora, and dashaflow.

## 8. Operations

Restart API:

```bash
docker compose -f docker-compose.prod.yml restart chart-api
```

Upgrade API:

```bash
git pull
docker compose -f docker-compose.prod.yml up -d --build
```

View logs:

```bash
docker compose -f docker-compose.prod.yml logs -f --tail=200 chart-api
```

Stop API:

```bash
docker compose -f docker-compose.prod.yml down
```
