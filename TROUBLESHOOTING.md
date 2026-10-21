# 🔧 AeroHealth Sentinel - Troubleshooting Guide

**Date:** June 17, 2026  
**Purpose:** Document actual issues encountered and their solutions

---

## 📋 **TABLE OF CONTENTS**

1. [Redis "Unhealthy" Status](#1-redis-unhealthy-status)
2. [Swagger UI 404 Error](#2-swagger-ui-404-error)
3. [psql Command Not Found](#3-psql-command-not-found)
4. [redis-cli Command Not Found](#4-redis-cli-command-not-found)
5. [Database Connection Issues](#5-database-connection-issues)
6. [Docker Container Networking](#6-docker-container-networking)

---

## 1️⃣ **REDIS "UNHEALTHY" STATUS**

### **Symptom:**

When checking backend health:
```bash
curl http://localhost:8000/health
```

Response shows:
```json
{
  "status": "degraded",
  "redis": "unhealthy",
  "database": "healthy"
}
```

### **Root Cause:**

Redis container is running **BUT** port 6379 is NOT exposed to Windows host machine.

FastAPI runs directly on Windows (not in Docker), so it cannot reach Redis on `localhost:6379`.

### **How to Diagnose:**

```bash
# Step 1: Check if Redis container exists
docker ps -a | grep redis

# Step 2: Look at port mapping
docker ps | grep redis
```

**❌ INCORRECT Output (Port NOT Exposed):**
```
aerohealth-redis   redis:7-alpine   Up   6379/tcp
                                         ^^^^^^^^
                                         Missing 0.0.0.0:6379->
```

**✅ CORRECT Output (Port Exposed):**
```
aerohealth-redis   redis:7-alpine   Up   0.0.0.0:6379->6379/tcp
                                         ^^^^^^^^^^^^^^^^^^^^^^
                                         Accessible from Windows
```

### **Solution:**

```bash
# Step 1: Get container name/ID
docker ps -a | grep redis

# Step 2: Stop and remove old container
docker stop aerohealth-redis
docker rm aerohealth-redis

# Step 3: Create new container WITH port mapping
docker run -d \
  --name aerohealth-redis \
  -p 6379:6379 \
  redis:7-alpine

# Step 4: Verify port is exposed
docker ps | grep redis
# Should show: 0.0.0.0:6379->6379/tcp

# Step 5: Test Redis connectivity
docker exec -it aerohealth-redis redis-cli ping
# Expected: PONG

# Step 6: Verify backend health
curl http://localhost:8000/health
# Expected: "redis": "healthy"
```

### **Why This Happens:**

When you create a Docker container without `-p` flag:
```bash
# Wrong (port not exposed):
docker run -d --name aerohealth-redis redis:7-alpine
```

The container runs, but port 6379 is only accessible **inside Docker network**, not from Windows.

With `-p 6379:6379` flag:
```bash
# Correct (port exposed):
docker run -d --name aerohealth-redis -p 6379:6379 redis:7-alpine
```

Docker publishes port 6379 to Windows `localhost:6379`.

### **Verification:**

After fix, backend startup logs should show:
```
INFO:     ✅ Redis connected
```

And health check:
```json
{
  "status": "healthy",
  "redis": "healthy",
  "database": "healthy"
}
```

---

## 2️⃣ **SWAGGER UI 404 ERROR**

### **Symptom:**

Opening http://localhost:8000/docs returns:
```json
{"detail":"Not Found"}
```

### **Root Cause:**

In `app/main.py`, Swagger UI is configured with custom path:
```python
app = FastAPI(
    title="AeroHealth Sentinel API",
    docs_url="/api/docs",  # ← Custom path, NOT /docs
    redoc_url="/api/redoc",
)
```

### **Solution:**

**❌ Wrong URL:**
```
http://localhost:8000/docs
```

**✅ Correct URL:**
```
http://localhost:8000/api/docs
```

### **Why This Configuration:**

Standard practice for production APIs:
- `/api/v1/...` for API endpoints
- `/api/docs` for documentation
- `/api/redoc` for alternative docs

Keeps documentation under `/api` namespace.

### **Alternative URLs:**

```bash
# OpenAPI JSON schema
http://localhost:8000/openapi.json

# ReDoc (alternative to Swagger)
http://localhost:8000/api/redoc

# Health check (no /api prefix)
http://localhost:8000/health
```

---

## 3️⃣ **PSQL COMMAND NOT FOUND**

### **Symptom:**

Running:
```bash
psql -U ahs_user -d aeroshield_db
```

Returns:
```
psql : The term 'psql' is not recognized as the name of a cmdlet, function, script file, or operable program.
```

### **Root Cause:**

PostgreSQL CLI tools (`psql.exe`) are not installed in Windows PATH.

### **IMPORTANT:**

**This is NOT a problem!** 🎉

PostgreSQL **database itself** runs inside Docker and works perfectly.

FastAPI logs show:
```
INFO:     ✅ Database connected
```

Alembic migrations succeed:
```
INFO  [alembic.runtime.migration] Running upgrade ...
```

### **Why You Don't Need psql:**

1. ✅ Backend connects to PostgreSQL via SQLAlchemy (Python library)
2. ✅ Connection URL: `postgresql+asyncpg://ahs_user:ahs_pass@localhost:5432/aeroshield_db`
3. ✅ Docker exposes port 5432 to Windows
4. ✅ Application works without `psql` binary

`psql` is a **management tool**, not required for application functionality.

### **If You Still Want psql (Optional):**

**Option 1: Use Docker exec (Recommended)**
```bash
# Access psql inside Docker container
docker exec -it aerohealth-postgres psql -U ahs_user -d aeroshield_db

# List tables
docker exec -it aerohealth-postgres psql -U ahs_user -d aeroshield_db -c "\dt"

# Run query
docker exec -it aerohealth-postgres psql -U ahs_user -d aeroshield_db -c "SELECT * FROM users;"
```

**Option 2: Install PostgreSQL on Windows**
1. Download PostgreSQL installer: https://www.postgresql.org/download/windows/
2. Run installer (only install client tools, not server)
3. Add `C:\Program Files\PostgreSQL\15\bin` to PATH
4. Restart terminal

**Option 3: Use pgAdmin (GUI)**
1. Install pgAdmin: https://www.pgadmin.org/download/
2. Connect to: `localhost:5432`
3. Username: `ahs_user`
4. Password: `ahs_pass`
5. Database: `aeroshield_db`

---

## 4️⃣ **REDIS-CLI COMMAND NOT FOUND**

### **Symptom:**

Running:
```bash
redis-cli ping
```

Returns:
```
redis-cli : The term 'redis-cli' is not recognized
```

### **Root Cause:**

Redis CLI tools are not installed in Windows PATH.

### **IMPORTANT:**

**This is NOT a problem!** 🎉

Redis **server itself** runs inside Docker and works perfectly.

Backend logs show:
```
INFO:     ✅ Redis connected
```

Health check shows:
```json
{"redis": "healthy"}
```

### **Why You Don't Need redis-cli:**

1. ✅ Backend connects to Redis via `redis.asyncio` (Python library)
2. ✅ Connection URL: `redis://localhost:6379/0`
3. ✅ Docker exposes port 6379 to Windows
4. ✅ Application works without `redis-cli` binary

`redis-cli` is a **management tool**, not required for application functionality.

### **If You Still Want redis-cli (Optional):**

**Option 1: Use Docker exec (Recommended)**
```bash
# Access redis-cli inside Docker container
docker exec -it aerohealth-redis redis-cli

# Ping test
docker exec -it aerohealth-redis redis-cli ping
# Returns: PONG

# Get all keys
docker exec -it aerohealth-redis redis-cli KEYS '*'

# Get specific key
docker exec -it aerohealth-redis redis-cli GET some_key
```

**Option 2: Install Redis on Windows**
1. Download Redis for Windows: https://github.com/microsoftarchive/redis/releases
2. Extract to `C:\redis`
3. Add `C:\redis` to PATH
4. Restart terminal

**Option 3: Use Redis Insight (GUI)**
1. Download: https://redis.com/redis-enterprise/redis-insight/
2. Connect to: `localhost:6379`
3. Graphical interface for Redis management

---

## 5️⃣ **DATABASE CONNECTION ISSUES**

### **Symptom:**

Backend fails to start with:
```
sqlalchemy.exc.OperationalError: could not connect to server
```

OR

Alembic migrations fail:
```
ConnectionRefusedError: [WinError 1225] The remote computer refused the network connection
```

### **Root Cause:**

PostgreSQL container is not running.

### **Diagnosis:**

```bash
# Check if container is running
docker ps | grep postgres

# If nothing appears, check all containers (including stopped)
docker ps -a | grep postgres
```

**Possible States:**

1. **Container doesn't exist:**
   ```
   (no output)
   ```
   → Need to create container

2. **Container exists but stopped:**
   ```
   aerohealth-postgres   postgres:15-alpine   Exited (0) 2 hours ago
   ```
   → Need to start container

3. **Container running but no port mapping:**
   ```
   aerohealth-postgres   postgres:15-alpine   Up   5432/tcp
   ```
   → Need to recreate with `-p 5432:5432`

4. **Container running with port mapping (Correct):**
   ```
   aerohealth-postgres   postgres:15-alpine   Up   0.0.0.0:5432->5432/tcp
   ```
   → Should work!

### **Solutions:**

**Case 1: Container Stopped**
```bash
docker start aerohealth-postgres
```

**Case 2: Container Doesn't Exist**
```bash
docker run -d \
  --name aerohealth-postgres \
  -e POSTGRES_USER=ahs_user \
  -e POSTGRES_PASSWORD=ahs_pass \
  -e POSTGRES_DB=aeroshield_db \
  -p 5432:5432 \
  postgres:15-alpine
```

**Case 3: Port Not Exposed**
```bash
# Stop and remove
docker stop aerohealth-postgres
docker rm aerohealth-postgres

# Recreate with port mapping
docker run -d \
  --name aerohealth-postgres \
  -e POSTGRES_USER=ahs_user \
  -e POSTGRES_PASSWORD=ahs_pass \
  -e POSTGRES_DB=aeroshield_db \
  -p 5432:5432 \
  postgres:15-alpine
```

### **Verification:**

```bash
# Check container status
docker ps | grep postgres
# Should show: 0.0.0.0:5432->5432/tcp

# Test connection from backend
curl http://localhost:8000/health
# Should show: "database": "healthy"

# Run migrations
alembic upgrade head
# Should succeed without errors
```

---

## 6️⃣ **DOCKER CONTAINER NETWORKING**

### **Understanding Port Mapping:**

When you run a Docker container, it gets its own network namespace.

**Without Port Mapping (`-p` flag):**
```bash
docker run -d --name mycontainer redis:7-alpine
```

- Container runs on Docker internal network (e.g., 172.17.0.2)
- Port 6379 is accessible ONLY from other Docker containers
- Windows applications **CANNOT** connect to `localhost:6379`

**With Port Mapping:**
```bash
docker run -d --name mycontainer -p 6379:6379 redis:7-alpine
```

- Docker forwards `localhost:6379` (Windows) → `172.17.0.2:6379` (container)
- Windows applications can connect to `localhost:6379`
- Other Docker containers can still connect via internal network

### **Check Port Mapping:**

```bash
docker ps
```

Look at the `PORTS` column:

| Ports | Meaning |
|-------|---------|
| `6379/tcp` | Port NOT exposed to Windows |
| `0.0.0.0:6379->6379/tcp` | Port exposed on all interfaces |
| `127.0.0.1:6379->6379/tcp` | Port exposed only on localhost |

### **AeroHealth Sentinel Docker Setup:**

**Required Containers:**

1. **PostgreSQL:**
   ```bash
   docker run -d \
     --name aerohealth-postgres \
     -e POSTGRES_USER=ahs_user \
     -e POSTGRES_PASSWORD=ahs_pass \
     -e POSTGRES_DB=aeroshield_db \
     -p 5432:5432 \
     postgres:15-alpine
   ```

2. **Redis:**
   ```bash
   docker run -d \
     --name aerohealth-redis \
     -p 6379:6379 \
     redis:7-alpine
   ```

**Verify All Containers:**
```bash
docker ps

# Should show:
# aerohealth-postgres   postgres:15-alpine   Up   0.0.0.0:5432->5432/tcp
# aerohealth-redis      redis:7-alpine       Up   0.0.0.0:6379->6379/tcp
```

### **Alternative: Docker Compose (Future Enhancement)**

Instead of running containers manually, you can create `docker-compose.yml`:

```yaml
version: '3.8'

services:
  postgres:
    image: postgres:15-alpine
    container_name: aerohealth-postgres
    environment:
      POSTGRES_USER: ahs_user
      POSTGRES_PASSWORD: ahs_pass
      POSTGRES_DB: aeroshield_db
    ports:
      - "5432:5432"
    volumes:
      - postgres_data:/var/lib/postgresql/data

  redis:
    image: redis:7-alpine
    container_name: aerohealth-redis
    ports:
      - "6379:6379"
    volumes:
      - redis_data:/data

volumes:
  postgres_data:
  redis_data:
```

Then start with:
```bash
docker-compose up -d
```

---

## 📊 **SUMMARY OF ACTUAL FIXES MADE (June 17, 2026)**

| Issue | Initial State | Root Cause | Fix Applied |
|-------|---------------|------------|-------------|
| Redis "unhealthy" | Container running but port not exposed | `docker run` without `-p` flag | Recreated with `-p 6379:6379` |
| Swagger 404 | User tried `/docs` | Custom path in `main.py` | Use `/api/docs` instead |
| psql not found | CLI tools not in PATH | Only Docker PostgreSQL installed | NOT A PROBLEM - use `docker exec` |
| redis-cli not found | CLI tools not in PATH | Only Docker Redis installed | NOT A PROBLEM - use `docker exec` |

### **Key Lesson:**

**"Command not found" ≠ "Service is broken"**

- ✅ PostgreSQL works WITHOUT `psql.exe` on Windows
- ✅ Redis works WITHOUT `redis-cli.exe` on Windows
- ✅ Applications connect via Python libraries, not CLI tools
- ✅ Use `docker exec` for management tasks

### **Final Working State:**

```bash
# Backend health
curl http://localhost:8000/health
# {"status":"healthy","redis":"healthy","database":"healthy"}

# Swagger UI
open http://localhost:8000/api/docs
# OpenAPI documentation loads

# Docker containers
docker ps
# aerohealth-postgres   Up   0.0.0.0:5432->5432/tcp
# aerohealth-redis      Up   0.0.0.0:6379->6379/tcp

# Backend logs
# INFO:     ✅ Redis connected
# INFO:     ✅ Database connected
# INFO:     ✅ API is ready to accept requests
```

---

## 🎯 **QUICK REFERENCE: Common Commands**

### **Docker Management:**
```bash
# List running containers
docker ps

# List all containers (including stopped)
docker ps -a

# Start container
docker start <container_name>

# Stop container
docker stop <container_name>

# Remove container
docker rm <container_name>

# View logs
docker logs <container_name>

# Execute command in container
docker exec -it <container_name> <command>
```

### **PostgreSQL (via Docker):**
```bash
# Access psql
docker exec -it aerohealth-postgres psql -U ahs_user -d aeroshield_db

# List tables
docker exec -it aerohealth-postgres psql -U ahs_user -d aeroshield_db -c "\dt"

# Run query
docker exec -it aerohealth-postgres psql -U ahs_user -d aeroshield_db -c "SELECT COUNT(*) FROM users;"
```

### **Redis (via Docker):**
```bash
# Access redis-cli
docker exec -it aerohealth-redis redis-cli

# Ping test
docker exec -it aerohealth-redis redis-cli ping

# Get all keys
docker exec -it aerohealth-redis redis-cli KEYS '*'

# Flush all data (careful!)
docker exec -it aerohealth-redis redis-cli FLUSHALL
```

### **Backend:**
```bash
# Start backend
cd C:\Users\hp\OneDrive\Desktop\Aviation
source venv/Scripts/activate
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload

# Run migrations
alembic upgrade head

# Check health
curl http://localhost:8000/health

# Open Swagger
start http://localhost:8000/api/docs
```

---

## 📝 **DEBUGGING CHECKLIST**

When something doesn't work, check in this order:

1. [ ] Are Docker containers running?
   ```bash
   docker ps
   ```

2. [ ] Are ports exposed correctly?
   ```bash
   docker ps | grep -E "5432|6379"
   # Should show 0.0.0.0:XXXX->XXXX/tcp
   ```

3. [ ] Is backend running?
   ```bash
   curl http://localhost:8000/health
   ```

4. [ ] Do backend logs show errors?
   ```bash
   # Check terminal where uvicorn is running
   ```

5. [ ] Are environment variables correct?
   ```bash
   cat .env | grep -E "DATABASE_URL|REDIS_URL"
   ```

6. [ ] Are migrations up to date?
   ```bash
   alembic current
   alembic upgrade head
   ```

7. [ ] Can you connect to PostgreSQL?
   ```bash
   docker exec -it aerohealth-postgres psql -U ahs_user -d aeroshield_db -c "SELECT 1;"
   ```

8. [ ] Can you connect to Redis?
   ```bash
   docker exec -it aerohealth-redis redis-cli ping
   ```

**If all above pass → Backend infrastructure is healthy! ✅**

Issue is likely in application code or mobile app configuration.

---

**Last Updated:** June 17, 2026  
**Status:** All documented issues resolved ✅
