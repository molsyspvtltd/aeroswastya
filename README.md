# AeroHealth Sentinel - Backend API

**Government-grade cross-border traveler health monitoring platform**  
Ebola detection across 3 airport checkpoints with ML-powered risk assessment

---

## 🏗️ Architecture

- **Backend**: Python 3.11 + FastAPI (async)
- **Database**: PostgreSQL 15 (async with asyncpg)
- **Cache**: Redis 7
- **Task Queue**: Celery
- **ORM**: SQLAlchemy 2.0 (async)
- **Migrations**: Alembic
- **Containerization**: Docker + Docker Compose

---

## 🚀 Quick Start

### 1. Prerequisites

- Python 3.11+
- PostgreSQL 15+
- Redis 7+
- Docker & Docker Compose (optional)

### 2. Docker Setup (IMPORTANT!)

**Start PostgreSQL and Redis containers:**

```bash
# Start PostgreSQL (with port exposed to Windows)
docker run -d \
  --name aerohealth-postgres \
  -e POSTGRES_USER=ahs_user \
  -e POSTGRES_PASSWORD=ahs_pass \
  -e POSTGRES_DB=aeroshield_db \
  -p 5432:5432 \
  postgres:15-alpine

# Start Redis (with port exposed to Windows)
docker run -d \
  --name aerohealth-redis \
  -p 6379:6379 \
  redis:7-alpine

# Verify containers are running with ports exposed
docker ps

# Expected output:
# aerohealth-postgres   Up   0.0.0.0:5432->5432/tcp
# aerohealth-redis      Up   0.0.0.0:6379->6379/tcp
```

**⚠️ CRITICAL:** Both containers MUST show `0.0.0.0:XXXX->XXXX/tcp` in the PORTS column!

If you see just `5432/tcp` or `6379/tcp`, the port is NOT exposed. See [TROUBLESHOOTING.md](TROUBLESHOOTING.md#1-redis-unhealthy-status).

### 3. Environment Setup

```bash
# Clone repository
cd Aviation

# Copy environment template
cp .env.example .env

# Edit .env with your credentials
nano .env
```

**Required environment variables**:
- `DATABASE_URL` - PostgreSQL connection string (default: `postgresql+asyncpg://ahs_user:ahs_pass@localhost:5432/aeroshield_db`)
- `REDIS_URL` - Redis connection string (default: `redis://localhost:6379/0`)
- `JWT_SECRET_KEY` - JWT signing key (use `openssl rand -hex 32`)
- `TWILIO_ACCOUNT_SID`, `TWILIO_AUTH_TOKEN`, `TWILIO_PHONE_NUMBER` - Twilio credentials
- `STEG_MASTER_SECRET` - Master secret for steganography (use `openssl rand -hex 32`)
- `INTERNAL_API_TOKEN` - Internal API token (use `openssl rand -hex 32`)
- `LIGHTNING_API_KEY` - Lightning AI API key for medical extraction (already in .env)
- `NVIDIA_API_KEY` - NVIDIA API key (optional, already in .env)

### 4. Installation (Local Development)

```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Run database migrations
alembic upgrade head

# Expected output:
# INFO  [alembic.runtime.migration] Running upgrade 471c0df58c32 -> 5f2e8a9b1c4d, add steg_jobs and config tables
# INFO  [alembic.runtime.migration] Running upgrade 5f2e8a9b1c4d -> 6a3b7c8d2e1f, add wearable provider and oauth fields

# Seed demo data (optional)
python scripts/seed_demo.py

# Run development server
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload

# Expected output:
# INFO:     ✅ Redis connected
# INFO:     ✅ Database connected
# INFO:     ✅ API is ready to accept requests
```

### 5. Verify Installation

```bash
# Check backend health
curl http://localhost:8000/health

# Expected response:
{
  "status": "healthy",
  "redis": "healthy",
  "database": "healthy"
}

# Open Swagger UI (note the /api prefix)
# Windows:
start http://localhost:8000/api/docs
# Linux/Mac:
open http://localhost:8000/api/docs
```

**If health shows "degraded" or "unhealthy":**
→ See **[TROUBLESHOOTING.md](TROUBLESHOOTING.md)** for solutions!

### 6. Installation (Docker Compose - Alternative)

```bash
# Start all services
docker-compose up -d

# Check status
docker-compose ps

# View logs
docker-compose logs -f backend

# Run migrations (first time only)
docker-compose exec backend alembic upgrade head

# Seed demo data
docker-compose exec backend python scripts/seed_demo.py

# Stop services
docker-compose down
```

---

---

## 📚 **DOCUMENTATION**

### **Quick Links:**

- 📘 **[UI Testing Guide](UI_TESTING_GUIDE.md)** - Complete step-by-step testing manual for all features
- 🔧 **[Troubleshooting Guide](TROUBLESHOOTING.md)** - Solutions to common Docker, Redis, PostgreSQL issues
- 📖 **[API Documentation](#api-documentation)** - Swagger UI and endpoint reference (below)

### **Important Notes:**

**⚠️ Docker Setup Required:**
- PostgreSQL runs in Docker container: `aerohealth-postgres` on port 5432
- Redis runs in Docker container: `aerohealth-redis` on port 6379
- Both containers MUST have ports exposed: `-p 5432:5432` and `-p 6379:6379`

**⚠️ Swagger UI Path:**
- Correct URL: `http://localhost:8000/api/docs` (NOT `/docs`)

**⚠️ Common "Command Not Found" Errors:**
- `psql: command not found` → NOT A PROBLEM! Use `docker exec -it aerohealth-postgres psql`
- `redis-cli: command not found` → NOT A PROBLEM! Use `docker exec -it aerohealth-redis redis-cli`

See **[TROUBLESHOOTING.md](TROUBLESHOOTING.md)** for detailed solutions.

---

## 📋 API Documentation

Once running, access:
- **Swagger UI**: http://localhost:8000/api/docs
- **ReDoc**: http://localhost:8000/api/redoc
- **Health Check**: http://localhost:8000/health

---

## 🧪 Testing

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=app --cov-report=html

# Run specific test file
pytest tests/test_auth.py -v
```

---

## 🌐 API Endpoints

**Total: 38 endpoints across 8 categories**

### Authentication (`/api/v1/auth`) - 5 endpoints
- `POST /register` - Register user (TRAVELER/AGENT)
- `POST /otp/send` - Send OTP via SMS
- `POST /otp/verify` - Verify OTP and get JWT tokens
- `POST /refresh` - Refresh access token
- `GET /me` - Get current user info

### ICD-10 Engine (`/api/v1/icd10`) - 3 endpoints
- `POST /compress` - Compress clinical data to payload
- `POST /expand` - Expand and verify payload
- `POST /symptoms-to-codes` - Convert symptoms to ICD-10 codes

### Checkpoint Operations (`/api/v1/checkpoint`) - 3 endpoints
- `POST /submit` - Submit health screening (core engine)
- `GET /journey/{traveler_id}` - Get traveler journey history
- `GET /history/{pnr}` - Get journey by PNR

### Wearable Devices (`/api/v1/wearable`) - 8 endpoints
- `GET /live/{traveler_id}` - Get live simulated reading
- `POST /sync` - Sync batch readings
- `GET /history/{traveler_id}` - Get historical readings
- `GET /simulate/time-series` - Generate demo time-series data
- `GET /connect/{provider}` - Initiate OAuth connection (mock)
- `GET /callback` - OAuth callback handler (mock)
- `GET /connections` - List connected wearables
- `DELETE /disconnect/{provider}` - Disconnect wearable

### Medical Document Extraction (`/api/v1/medical`) - 4 endpoints
- `POST /upload` - Upload PDF medical document (LLM extraction)
- `GET /{file_id}` - Get extraction results
- `GET /traveler/{traveler_id}/documents` - List traveler's documents
- `GET /traveler/{traveler_id}/autofill` - Auto-fill form from latest extraction

### AI Health Questionnaire (`/api/v1/questionnaire`) - 3 endpoints
- `POST /start` - Start new chat session
- `POST /message` - Send message to AI assistant
- `GET /{chat_id}` - Get chat history

### Admin Dashboard (`/api/v1/admin`) - 3 endpoints
- `GET /dashboard` - Get dashboard statistics
- `GET /cases` - List cases with filters
- `PATCH /case/{case_id}/status` - Update case status

### Internal/Steganography (`/api/v1/internal/steg`) - 7 endpoints
- `POST /embed` - Embed data in photo (synchronous)
- `POST /extract` - Extract data from photo (synchronous)
- `GET /integrity/{traveler_id}/{checkpoint_number}` - Verify photo integrity
- `POST /enqueue` - Enqueue background job (Redis queue)
- `GET /status/{job_id}` - Get job status
- `GET /queue/stats` - Get queue statistics
- `GET /config` - Get runtime configuration

### System (`/`) - 2 endpoints
- `GET /` - Root endpoint
- `GET /health` - Health check (Redis + Database)

---

## 🔐 Authentication

All protected endpoints require JWT Bearer token:

```bash
# 1. Register
curl -X POST http://localhost:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{"phone": "+254712345678", "full_name": "John Doe", "role": "TRAVELER"}'

# 2. Request OTP
curl -X POST http://localhost:8000/api/v1/auth/otp/send \
  -H "Content-Type: application/json" \
  -d '{"phone": "+254712345678"}'

# 3. Verify OTP (get tokens)
curl -X POST http://localhost:8000/api/v1/auth/otp/verify \
  -H "Content-Type: application/json" \
  -d '{"phone": "+254712345678", "otp": "123456"}'

# 4. Use access token
curl -X GET http://localhost:8000/api/v1/auth/me \
  -H "Authorization: Bearer <access_token>"
```

---

## 📊 Database Schema

9 tables:
1. **users** - TRAVELER, AGENT, ADMIN roles
2. **checkpoints** - Airport metadata with GPS
3. **health_records** - Append-only screening data
4. **steganography_blobs** - Photo metadata (keys NOT stored)
5. **alerts** - Risk alert audit trail
6. **icd10_mappings** - Medical code reference
7. **wearable_readings** - Time-series vitals
8. **audit_logs** - Immutable log with hash chain
9. **cases** - RED/AMBER case management

---

## 🤖 ML Integration (Intern Module)

The ML bridge (`app/ml/ml_bridge.py`) uses fallback implementations until intern delivers.

**Integration Steps** (when ML module is ready):
1. Place intern's module in `app/ml/intern_module/`
2. Uncomment imports in `ml_bridge.py`
3. Comment out fallback methods
4. Test with existing integration tests

**Contract**: Intern must deliver 4 functions:
- `predict_risk()` - Risk scoring (0.0-1.0)
- `analyse_trends()` - Health trend analysis
- `detect_anomaly()` - Anomaly detection
- `generate_clinical_summary()` - LLM-based summary

---

## 🔒 Steganography Module

Steganography implementation is **CONFIDENTIAL IP**.

The stub (`app/steg/steg_stub.py`) logs operations without performing real embedding/extraction.

Real implementation (handled separately):
- LSB steganography (PNG photos)
- AES-256-GCM encryption
- HMAC key derivation
- SHA-256 photo integrity verification

**Never share steganography implementation with external parties.**

---

## 📦 Project Structure

```
Aviation/
├── app/
│   ├── core/           # Config, database, security
│   ├── models/         # SQLAlchemy models
│   ├── schemas/        # Pydantic schemas
│   ├── services/       # Business logic
│   ├── routers/        # API endpoints
│   ├── ml/             # ML bridge (intern integration point)
│   ├── steg/           # Steganography stub
│   ├── utils/          # Utilities
│   └── main.py         # FastAPI app
├── tests/              # Test suite
├── scripts/            # Seed data, utilities
├── alembic/            # Database migrations
├── logs/               # Application logs
├── docker-compose.yml  # Docker orchestration
├── Dockerfile          # Backend container
├── requirements.txt    # Python dependencies
└── README.md           # This file
```

---

## 🐛 Debugging

### View Logs

```bash
# Docker
docker-compose logs -f backend

# Local
tail -f logs/app.log
```

### Database Inspection

```bash
# Connect to PostgreSQL (Docker)
docker-compose exec postgres psql -U ahs_user -d aeroshield_db

# Connect to Redis (Docker)
docker-compose exec redis redis-cli

# List tables
\dt

# Query users
SELECT * FROM users;
```

---

## 🚦 Checkpoint Flow (14 Steps)

When an agent submits a health screening:

1. ✅ Validate traveler and checkpoint
2. ✅ Build ICD-10 codes from symptoms
3. ✅ Compress to signed payload
4. ✅ Fetch journey history
5. ✅ Run ML risk scoring
6. ✅ Run trend analysis
7. ✅ Run anomaly detection
8. ✅ Generate clinical summary (LLM)
9. ✅ Determine checkpoint status (GREEN/AMBER/RED)
10. ✅ Save health record to DB
11. ✅ Trigger steg embedding (stub)
12. ✅ Trigger alerts if AMBER/RED
13. ✅ Auto-create case if RED
14. ✅ Log to audit trail

---

## 📝 Demo Scenarios

After seeding data, test these scenarios:

**Scenario A: Healthy Traveler**
- Phone: `+254712000001`
- PNR: `DEMO001`
- Expected: GREEN status

**Scenario B: Ebola Case**
- Phone: `+254712000002`
- PNR: `DEMO002`
- Expected: RED status, case created

**Scenario C: Dengue False Positive**
- Phone: `+971500002003`
- PNR: `DEMO003`
- Expected: AMBER status

**Scenario D: Recovered Patient**
- Phone: `+919800002004`
- PNR: `DEMO004`
- Expected: GREEN status (improving trend)

---

## 🔧 Troubleshooting

**Issue**: Database connection failed  
**Fix**: Check `DATABASE_URL` in `.env`, ensure PostgreSQL is running

**Issue**: Redis connection failed  
**Fix**: Check `REDIS_URL` in `.env`, ensure Redis is running

**Issue**: Twilio SMS not sending  
**Fix**: Check Twilio credentials, verify phone number format (+CountryCode)

**Issue**: Alembic migration conflicts  
**Fix**: `alembic downgrade -1` then `alembic upgrade head`

---

## 📞 Support

For issues or questions:
- Check logs: `logs/app.log`
- Run tests: `pytest -v`
- Check API docs: http://localhost:8000/api/docs

---

## 📄 License

**Proprietary** - AeroHealth Sentinel  
© 2026 - All Rights Reserved

---

**Built with ❤️ for aviation health security**
