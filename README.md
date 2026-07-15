# Vedic Chart Miniapp

微信小程序形式的吠陀星盘文字排盘 MVP。

本项目只展示由 `vendor/vedic-calculator` 确定性计算得到的基础排盘事实，不输出 AI 解读、预测结论、读盘报告、职业/感情/合盘/校时等内容。

## Structure

- `apps/wechat-miniapp/` 微信小程序原生 TypeScript/WXML/WXSS
- `services/chart-api/` FastAPI 排盘接口
- `vendor/vedic-calculator/` 来自 `CNWU16/vedic-astro-skills` 的 calculator skill
- `tools/` 地点数据生成和校验工具
- `data/` 构建期地点数据
- `docs/` 项目约束和接口文档

## Calculator Source

- Source repo: https://github.com/CNWU16/vedic-astro-skills
- Source commit: `64691ead9f29e9d0c2248b6459a37f3963c38883`
- Import path: `vendor/vedic-calculator/scripts`

The calculator uses True Chitrapaksha sidereal settings and Mean Node according to the checked source. See `docs/calculation-policy.md`.

## Run API

If the checked-in calculator virtual environment is already present, start the local API with:

```powershell
powershell -ExecutionPolicy Bypass -File .\tools\start_chart_api.ps1
```

Keep this terminal open while debugging in 微信开发者工具. If the API is not running, the miniapp request to `http://127.0.0.1:8000/api/v1/charts/calculate` will fail with `net::ERR_CONNECTION_REFUSED`.

To start it in the background instead:

```powershell
powershell -ExecutionPolicy Bypass -File .\tools\start_chart_api.ps1 -Detached
```

For real-device debugging, the phone cannot reach `127.0.0.1` on your computer. Start the API on the LAN:

```powershell
powershell -ExecutionPolicy Bypass -File .\tools\stop_chart_api.ps1
powershell -ExecutionPolicy Bypass -File .\tools\start_chart_api.ps1 -Detached -Lan
```

Then set `device` in `apps/wechat-miniapp/config/api.ts` to your computer WLAN IP, for example:

```ts
device: "http://10.230.97.132:8000/api/v1"
```

The phone and computer must be on the same network, and Windows Firewall must allow inbound access to port `8000`.

Then verify:

```powershell
Invoke-RestMethod http://127.0.0.1:8000/api/v1/health
```

To create a fresh API environment instead:

```bash
cd services/chart-api
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements-dev.txt
.venv\Scripts\python -m pip install "pysweph>=2.10.3.5" "pytz>=2024.1"
.venv\Scripts\python -m pip install "dashaflow>=0.3" --no-deps
.venv\Scripts\python -m pip install "PyJHora==4.8.6"
.venv\Scripts\python -m uvicorn app.main:app --reload
```

Open `http://127.0.0.1:8000/docs`.

`vendor/vedic-calculator/scripts/check_env.py` is still useful for diagnosis, but the API process must run in an environment that contains the calculator dependencies.

## WeChat Miniapp

Open `apps/wechat-miniapp` in 微信开发者工具. The AppID is configured as `wx47aabc068e16176c`.

The miniapp API environment and base URLs are in `apps/wechat-miniapp/config/api.ts`.

Before uploading a release build for CloudBase Cloud Run, the project is already configured as:

```ts
export const ACTIVE_API_ENV: ApiEnvironment = "production";
export const ACTIVE_API_TRANSPORT: ApiTransport = "cloud-container";
export const CLOUD_ENV_ID = "cloud1-d1gy4lawxfafffe9a";
export const CLOUD_CONTAINER_SERVICE = "vedic-chart-api";
```

Run:

```powershell
powershell -ExecutionPolicy Bypass -File .\tools\check_release_readiness.ps1
```

## Production Deployment

Production deployment files:

- `.dockerignore`
- `.env.example`
- `docker-compose.prod.yml`
- `deploy/nginx/vedic-chart-api.conf`
- `docs/deploy-production.md`

Read `docs/deploy-production.md` before uploading a release build.

## Location Data

The checked-in `data/location_catalog.json` is a development seed so the app can run without an Amap key. For production data, generate a complete catalog:

```bash
$env:AMAP_KEY="your_key"
python tools/sync_amap_districts.py
python tools/build_location_catalog.py
python tools/validate_location_catalog.py data/location_catalog.json
python tools/sync_location_catalog_to_miniapp.py
```

This updates both backend and miniapp location catalogs.

## License Risk

上线前必须完成许可证审查：

- `CNWU16/vedic-astro-skills` AGPL-3.0 / commercial notice
- Swiss Ephemeris commercial license
- PyJHora license
- dashaflow license
- 服务端代码是否需要开源

This repository does not provide legal advice.
