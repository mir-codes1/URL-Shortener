# URL Shortener: CI/CD Project Roadmap

> A boring app with a professional path to production.
> The pipeline is the project. The app is just something to ship.

## Architecture

```
Browser ──> Frontend host (Caddy)                 ──> Backend host (FastAPI)
            ├─ serves static frontend files            ├─ rejects requests without valid X-Frontend-Key
            └─ /api/* → proxy + adds X-Frontend-Key    └─ Postgres (+ optional Redis)
```

- **Backend:** Python + FastAPI, REST API, Postgres
- **Frontend:** plain HTML/CSS/JS (no build step), served by Caddy
- **Pipelines:** one CI workflow per service (path-filtered), one shared deploy workflow for UAT → Prod
- **Auth between them:** shared secret header, added server-side by the proxy and never present in browser code
- **Hosted separately:** two hosts, two images, two deploy jobs

## Principles

- **Build once, promote everywhere.** One image per service per commit (tagged by SHA) moves from UAT to Prod unchanged.
- **Only config changes between environments.** Secrets, URLs and domains are injected per environment. The frontend calls the relative path `/api`, so it never has a backend URL baked in.
- **Continuous delivery.** Automatic up to UAT, human approval to reach Prod.
- **Backend first, backward compatible.** Deploy the backend before the frontend. Add API fields, don't rename or remove them in one release.
- **Everything in code.** Workflows, infrastructure and server setup all live in the repo.
- **Break it on purpose.** Every safety net gets tested by failing through it.
- **Write down the why.** Each phase ends with a README note on the decisions made.

## Repo Layout

```
/backend      FastAPI app, tests, Dockerfile
/frontend     frontend source, Caddyfile, Dockerfile
/infra        Terraform, cloud-init or Ansible
/.github      workflows
project.md
README.md
```

## Phase 0: The App

### Backend (FastAPI)
- [ ] `POST /shorten` takes a long URL and returns a short code
- [ ] `GET /{code}` redirects to the long URL
- [ ] `GET /health` reports app and database status (exempt from the key check)
- [ ] Postgres via SQLAlchemy or SQLModel
- [ ] Migrations with Alembic
- [ ] Frontend-key check as a FastAPI dependency (401 if missing or wrong)
- [ ] Key read from an environment variable, never hard-coded
- [ ] Unit tests: code generation, URL validation, key check
- [ ] Integration tests against a real database
- [ ] `Dockerfile`

### Frontend
- [ ] `index.html`, `style.css`, `app.js` (no framework, no build step)
- [ ] Form to submit a URL and show the short link
- [ ] All API calls go to the relative path `/api/...`
- [ ] Caddyfile: serve static files and proxy `/api/*` to the backend with `X-Frontend-Key`
- [ ] Backend URL and key come from environment variables in Caddy
- [ ] `Dockerfile` (Caddy image with the static files and Caddyfile copied in)

### Local dev
- [ ] `docker-compose.yml` runs frontend, backend and Postgres together
- [ ] `.env.example` lists every required variable (no real values)
- [ ] README: how to run locally

## Phase 1: CI Basics

- [ ] `backend-ci.yml`: lint (ruff), tests (pytest with a Postgres service container)
- [ ] `frontend-ci.yml`: lint JS/HTML (optional), validate the Caddyfile (`caddy validate`)
- [ ] Path filters: `backend/**` triggers only backend CI, `frontend/**` only frontend CI
- [ ] Branch protection on `main`: PRs only, required checks must pass
- [ ] Break it: open a PR with a failing test and confirm it's blocked
- [ ] README: what CI checks and why

## Phase 2: Build and Publish

- [ ] On merge, build the image only for the service that changed
- [ ] Push both images to GitHub Container Registry (GHCR)
- [ ] Tag images with the commit SHA
- [ ] Use build caching to speed up builds
- [ ] Images build only if tests pass
- [ ] README: tagging strategy and why

## Phase 3: Deploy to Real Hosts

- [ ] Rent two cheap VMs (or one per service, if cost matters start with one VM and separate stacks)
- [ ] Install Docker and Docker Compose on each host
- [ ] Deploy user and SSH key per host (no root, no passwords)
- [ ] GitHub Secrets: SSH keys, database credentials, `FRONTEND_KEY`
- [ ] Pipeline SSHes in, pulls the SHA-tagged image and restarts the stack
- [ ] Postgres data on a persistent volume
- [ ] HTTPS on both hosts (Caddy handles this automatically)
- [ ] Domains: `app.yourdomain` (frontend) and `api.yourdomain` (backend)
- [ ] Verify: `curl` to the backend without the key returns 401
- [ ] README: deploy flow diagram

## Phase 4: Make It Safe

- [ ] Post-deploy health check for each service
- [ ] Automatic rollback to the previous SHA if a health check fails
- [ ] Record the currently deployed SHA per service
- [ ] Rate limiting on the backend (for example `slowapi`)
- [ ] Break it: deploy a backend that crashes on startup and watch the rollback
- [ ] Break it: deploy with a missing or wrong `FRONTEND_KEY` and confirm it's caught
- [ ] README: rollback and abuse-protection strategy

## Phase 5: Environments (UAT and Prod)

- [ ] One shared `deploy.yml` handles both services (not a deploy pipeline per service)
- [ ] When only one service changed, redeploy it and keep the other's current SHA
- [ ] GitHub Environments: `uat` and `production`, each with its own secrets (including a different `FRONTEND_KEY`)
- [ ] UAT stacks for both services (separate hosts, or separate stacks on subdomains)
- [ ] Merge to `main` auto-deploys to UAT: backend first, then frontend
- [ ] **Automated verification on UAT:**
  - [ ] Smoke tests: health checks, shorten and redirect respond correctly
  - [ ] E2E tests (Playwright) through the full chain: browser → Caddy → FastAPI → Postgres
  - [ ] Auth check: direct backend call without the key returns 401
  - [ ] Integration checks: migrations applied, database reachable, config correct
- [ ] Pipeline stops if UAT verification fails
- [ ] `production` requires manual approval (required reviewer)
- [ ] **Manual UAT:** click through as a real user before approving
- [ ] Promote the *same* image SHAs to Prod (no rebuild)
- [ ] Health checks and rollback on Prod too
- [ ] Break it: rename an API field in the backend only, and see what catches it
- [ ] README: promotion flow, deploy order, and delivery vs. deployment

## Phase 6: Infrastructure as Code

- [ ] Terraform defines hosts, firewalls, DNS and SSH keys
- [ ] Backend firewall accepts HTTPS only from the frontend host's IP
- [ ] Remote Terraform state (not on your laptop)
- [ ] Server setup with cloud-init or Ansible (Docker, users)
- [ ] Break it: destroy the UAT hosts and rebuild them entirely from code
- [ ] Optional: pipeline runs `terraform plan` on infra PRs
- [ ] README: how to rebuild everything from scratch

## Phase 7: Stretch Goals

- [ ] Alembic migrations as their own pipeline step, before the backend deploys
- [ ] Zero-downtime deploys (blue-green behind Caddy)
- [ ] Image vulnerability scanning (Trivy) that fails the build on critical CVEs
- [ ] Dependency update bot (Dependabot or Renovate)
- [ ] Secret rotation: change `FRONTEND_KEY` without downtime (accept old and new keys briefly)
- [ ] API contract tests (OpenAPI schema checked in CI)
- [ ] Basic monitoring and uptime alerts
- [ ] Centralized logs
- [ ] Release tags or versioning for Prod deploys
- [ ] Database backups, plus a tested restore

## Later (Next Project)

- [ ] Move the whole thing onto Kubernetes

## Decision Log

| Date | Decision | Why |
|------|----------|-----|
|      | Frontend proxies `/api` with a server-side secret | Browser code can't hold secrets; also keeps the frontend build environment-agnostic |
|      | Monorepo with path-filtered workflows | Simpler than two repos while learning |
|      | Plain HTML frontend | Keeps attention on the pipeline, not the UI |
|      | Two CI workflows, one deploy workflow | Services build independently but ship together: one approval, guaranteed deploy order, tested as a pair |

## Break-It Log

| What I broke | Did the pipeline catch it? | What I learned |
|--------------|----------------------------|----------------|
|              |                            |                |