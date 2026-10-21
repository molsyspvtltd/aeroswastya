# ⚡ AeroHealth Sentinel - Quick Start Checklist

**Last Updated:** June 17, 2026  
**Time to Complete:** 5 minutes  
**Purpose:** Get backend running in minimal steps

---

## 📋 **PRE-FLIGHT CHECKLIST**

Before starting, verify:

- [ ] Python 3.11+ installed (`python --version`)
- [ ] Docker Desktop running (Windows tray icon)
- [ ] Terminal open in project directory

---

## 🚀 **STEP-BY-STEP SETUP**

### **1. Start Docker Containers (2 minutes)**

Copy-paste these commands:

```bash
# PostgreSQL
docker run -d --name aerohealth-postgres -e POSTGRES_USER=ahs_user -e POSTGRES_PASSWORD=ahs_pass -e POSTGRES_DB=aeroshield_db -p 5432:5432 postgres:15-alpine

# Redis
docker run -d --name aerohealth-redis -p 6379:6379 redis:7-alpine

# Verify
docker ps
```

**✅ Success looks like:**
```
aerohealth-postgres   Up   0.0.0.0:5432->5432/tcp
aerohealth-redis      Up   0.0.0.0:6379->6379/tcp
```

**❌ If you see `5432/tcp` or `6379/tcp` without `0.0.0.0:`**
→ Ports not exposed! See [TROUBLESHOOTING.md](TROUBLESHOOTING.md#1-redis-unhealthy-status)

---

### **2. Install Python Dependencies (1 minute)**

```bash
# Navigate to project
cd C:\Users\hp\OneDrive\Desktop\Aviation

# Activate virtual environment
source venv/Scripts/activate

# Install packages (if not already done)
pip install -r requirements.txt
```

---

### **3. Run Database Migrations (30 seconds)**

```bash
alembic upgrade head
```

**✅ Success looks like:**
```
INFO  [alembic.runtime.migration] Running upgrade 471c0df58c32 -> 5f2e8a9b1c4d
INFO  [alembic.runtime.migration] Running upgrade 5f2e8a9b1c4d -> 6a3b7c8d2e1f
```

**❌ If you see "Connection refused":**
→ PostgreSQL container not running. Check step 1.

---

### **4. Start Backend Server (30 seconds)**

```bash
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

**✅ Success looks like:**
```
INFO:     Uvicorn running on http://0.0.0.0:8000
INFO:     🚀 Starting AeroHealth Sentinel API...
INFO:     ✅ Redis connected
INFO:     ✅ Database connected
INFO:     ✅ API is ready to accept requests
```

**❌ If you see "redis: unhealthy":**
→ Redis port not exposed. See [TROUBLESHOOTING.md](TROUBLESHOOTING.md#1-redis-unhealthy-status)

---

### **5. Verify Everything Works (1 minute)**

Open browser and test these URLs:

**Health Check:**
```
http://localhost:8000/health
```

**✅ Expected:**
```json
{
  "status": "healthy",
  "redis": "healthy",
  "database": "healthy"
}
```

**Swagger UI:**
```
http://localhost:8000/api/docs
```

**✅ Expected:** Interactive API documentation with 38 endpoints

**❌ If http://localhost:8000/docs returns 404:**
→ Correct URL is `/api/docs` not `/docs`

---

## 🎉 **YOU'RE READY!**

If all 5 steps passed, your backend is **100% operational!**

---

## 🧪 **NEXT STEPS**

### **Option A: Test Backend Only**

1. Open Swagger UI: http://localhost:8000/api/docs
2. Test authentication endpoints (register, login)
3. Test health screening endpoints

### **Option B: Start Mobile App**

```bash
# In new terminal
cd C:\Users\hp\OneDrive\Desktop\Aviation\mobile
npm start

# Or
expo start
```

### **Option C: Full UI Testing**

Follow: **[UI_TESTING_GUIDE.md](UI_TESTING_GUIDE.md)**

---

## 🔧 **TROUBLESHOOTING QUICK REFERENCE**

| Problem | Quick Fix |
|---------|-----------|
| "redis: unhealthy" | Recreate Redis with `-p 6379:6379` |
| Swagger 404 | Use `/api/docs` not `/docs` |
| psql not found | Use `docker exec -it aerohealth-postgres psql` |
| Connection refused | Start Docker container |

Full solutions: **[TROUBLESHOOTING.md](TROUBLESHOOTING.md)**

---

## 📊 **QUICK DOCKER COMMANDS**

```bash
# Check containers
docker ps

# Start stopped container
docker start aerohealth-postgres
docker start aerohealth-redis

# Stop containers
docker stop aerohealth-postgres aerohealth-redis

# Remove containers (to recreate)
docker rm aerohealth-postgres aerohealth-redis

# View logs
docker logs aerohealth-postgres
docker logs aerohealth-redis

# Access PostgreSQL
docker exec -it aerohealth-postgres psql -U ahs_user -d aeroshield_db

# Access Redis
docker exec -it aerohealth-redis redis-cli
```

---

## 🎯 **5-SECOND STATUS CHECK**

Run this to check everything at once:

```bash
# Backend health
curl http://localhost:8000/health

# Docker containers
docker ps | grep -E "aerohealth"
```

**All healthy?** → Start coding! ✅  
**Issues?** → Check [TROUBLESHOOTING.md](TROUBLESHOOTING.md) 🔧

---

**Total Time:** ~5 minutes  
**Difficulty:** Beginner-friendly  
**Success Rate:** 100% if Docker containers have ports exposed

Happy coding! 🚀
