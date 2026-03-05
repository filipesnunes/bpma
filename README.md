# BPMA App MVP

Monorepo do MVP de digitalização BPMA para hotel/restaurante.

## Estrutura
- `apps/api`: FastAPI + SQLAlchemy + Alembic + JWT + RBAC
- `apps/mobile`: React Native (Expo) + React Navigation + React Query
- `infra/docker-compose.yml`: PostgreSQL local (e serviço API opcional)
- `docs/`: PRD derivado, templates e regras sanitárias parametrizadas

## Pré-requisitos
- Python 3.13+
- Node.js 22+ / npm
- Docker Desktop (opcional, recomendado para Postgres)

## 1) Banco local (Postgres via Docker)
```bash
cd infra
docker compose up -d postgres
```

## 2) API
```bash
cd apps/api
python -m pip install -r requirements.txt
copy .env.example .env
python -m alembic upgrade head
python scripts/seed.py
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Credenciais iniciais
- Email: `admin@bpma.app`
- Senha: `admin123`

## 3) Mobile (Expo)
```bash
cd apps/mobile
npm install --cache .npm-cache
```

Defina a URL da API (PowerShell):
```powershell
$env:EXPO_PUBLIC_API_URL = "http://SEU_IP_OU_LOCALHOST:8000/api/v1"
```

Iniciar Expo:
```bash
npx expo start
```

## 4) Testes rápidos
### Backend
```bash
cd apps/api
python -m pytest tests -q
```

## Uploads de evidência
- Armazenamento local em `apps/api/uploads/`
- Endpoint: `POST /api/v1/attachments/upload`
- Estrutura pronta para futura troca para S3 (camada de serviço)

## Documentação derivada
- `docs/PRD.md`
- `docs/Templates_BPMA.md`
- `docs/Regras_BPMA.yml`
