# AeroHealth Sentinel - Testing Checklist ✅

**Phase 5: Integration & Testing**  
**Date:** June 16, 2026

---

## ✅ COMPLETED (Phase 1-4 + Phase 5 Setup)

### **Backend Development**
- ✅ FastAPI app structure
- ✅ PostgreSQL + SQLAlchemy models
- ✅ JWT authentication + OTP service
- ✅ ML risk scoring (Random Forest)
- ✅ Steganography service (LSB)
- ✅ API endpoints (auth, users, checkpoints, cases, steg)
- ✅ Logging + error handling
- ✅ CORS configuration
- ✅ Internal API token protection

### **Mobile Development**
- ✅ React Native 0.76.3 setup
- ✅ Design system (colors, typography, spacing)
- ✅ Base components (Text, Button, Card, Input, OfflineBanner)
- ✅ Redux store (auth, checkpoint slices)
- ✅ API client with JWT interceptors
- ✅ 15 screens (4 auth + 5 traveler + 6 agent)
- ✅ Navigation (Root, Auth, Traveler, Agent)
- ✅ Error handling utilities
- ✅ Network status detection
- ✅ Offline banner component

### **Documentation**
- ✅ Phase 1-2-3 Complete Summary
- ✅ Phase 4 Complete - Agent Screens
- ✅ Phase 5 - Integration Testing Guide
- ✅ COMPLETE PROJECT SUMMARY
- ✅ Startup scripts (start-backend.bat, start-mobile.bat)

---

## 🔧 PREREQUISITES FOR TESTING

### **1. Install Database & Redis** (REQUIRED)

#### PostgreSQL:
```bash
# Option A: Windows installer
# Download: https://www.postgresql.org/download/windows/
# Install with default port 5432

# Option B: Docker
docker run --name postgres -e POSTGRES_PASSWORD=ahs_pass -e POSTGRES_USER=ahs_user -e POSTGRES_DB=aeroshield_db -p 5432:5432 -d postgres:15
```

#### Redis:
```bash
# Option A: Windows (WSL or direct)
# Download: https://redis.io/download

# Option B: Docker
docker run --name redis -p 6379:6379 -d redis:7
```

#### Verify services:
```bash
# Check PostgreSQL
psql -U ahs_user -d aeroshield_db -h localhost

# Check Redis
redis-cli ping
# Should return: PONG
```

### **2. Run Database Migrations**
```bash
cd Aviation
source venv/Scripts/activate
alembic upgrade head
```

### **3. Environment Configuration**

Verify `.env` file has correct values:
```env
DATABASE_URL=postgresql+asyncpg://ahs_user:ahs_pass@localhost:5432/aeroshield_db
REDIS_URL=redis://localhost:6379/0
INTERNAL_API_TOKEN=dev-internal-secret-token-12345  # MUST match mobile app!
```

---

## ⏳ READY TO TEST (Once Prerequisites Done)

### **Test 1: Start Backend**
```bash
cd Aviation
./start-backend.bat

# OR manually:
source venv/Scripts/activate
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

**Verify:**
- [ ] Server starts without errors
- [ ] Logs show "Application startup complete"
- [ ] http://localhost:8000/docs loads (Swagger UI)
- [ ] http://localhost:8000/health returns `{"status": "healthy"}`

---

### **Test 2: API Endpoints (via Swagger UI)**

Open: http://localhost:8000/docs

#### **Auth Endpoints:**
- [ ] `POST /api/v1/auth/otp/send` - Send OTP
  - Input: `{"phone": "+919876543210"}`
  - Expected: `{"message": "OTP sent successfully"}` (or Twilio error if not configured)

- [ ] `POST /api/v1/auth/otp/verify` - Verify OTP
  - Input: `{"phone": "+919876543210", "otp": "123456"}`
  - Expected: JWT access_token + refresh_token + user object

#### **Protected Endpoints (requires JWT):**
- [ ] `GET /api/v1/users/me` - Get profile
  - Click "Authorize" → Enter JWT token from login
  - Expected: User profile object

- [ ] `GET /api/v1/checkpoints/` - List checkpoints
  - Expected: Array of checkpoint objects

---

### **Test 3: Start Mobile App**
```bash
cd Aviation/mobile
./start-mobile.bat
# Select option [1] - Start Metro + Android
```

**Verify:**
- [ ] Metro bundler starts
- [ ] Android emulator launches
- [ ] App loads splash screen
- [ ] Navigate to RoleSelection screen

---

### **Test 4: Mobile Authentication**

#### **Traveler Login:**
1. [ ] Select "Traveler" role
2. [ ] Enter phone: `+919876543210`
3. [ ] Tap "Send OTP"
4. [ ] Expected: Success toast or error alert
5. [ ] Enter OTP: `123456` (dev mode bypass)
6. [ ] Tap "Verify"
7. [ ] Expected: Navigate to TravelerHomeScreen
8. [ ] Verify: User data loaded, tabs visible

#### **Agent Login:**
1. [ ] Logout → Select "Agent" role
2. [ ] Enter phone: `+919876543211`
3. [ ] Complete OTP flow
4. [ ] Expected: Navigate to AgentDashboardScreen
5. [ ] Verify: Dashboard stats visible, tabs visible

---

### **Test 5: Agent Screening Workflow**

#### **GREEN Status (Normal Traveler):**
1. [ ] Agent: Tap "Scan Traveler QR"
2. [ ] Tap "Simulate Scan" (mock data: `1247|AI302|2`)
3. [ ] Navigate to HealthEntryForm
4. [ ] Fill form:
   - Temperature: `36.8°C` ✅
   - Heart Rate: `72`
   - SpO2: `98`
   - Symptoms: None
   - Swab: NEGATIVE
   - Notes: "Traveler appears healthy"
5. [ ] Tap "Submit Screening"
6. [ ] Expected:
   - Loading indicator
   - Navigate to RiskDisplayScreen
   - Status badge: GREEN
   - Risk score: ~15% (LOW)
   - Next steps: "Allow travel"
7. [ ] Tap "Complete Screening"
8. [ ] Expected: Navigate back to Dashboard

#### **AMBER Status (Monitor):**
1. [ ] Repeat screening with:
   - Temperature: `37.8°C` ⚠️
   - Symptoms: Fever, Headache
   - Swab: NEGATIVE
2. [ ] Expected:
   - Status: AMBER
   - Risk score: ~55% (MEDIUM)
   - Next steps: "Notify next checkpoint, Monitor symptoms"

#### **RED Status (Quarantine + Escalation):**
1. [ ] Repeat screening with:
   - Temperature: `39.5°C` 🚨
   - SpO2: `89%`
   - Symptoms: Fever, Nausea, Vomiting, Diarrhea, Muscle Pain
   - Swab: POSITIVE 🚨
2. [ ] Expected:
   - Status: RED
   - Risk score: ~92% (HIGH)
   - "Escalate Case" button visible
3. [ ] Tap "Escalate Case"
4. [ ] Fill escalation form:
   - Type: ICMR
   - Urgency: HIGH
   - Description: "Confirmed positive swab, high fever, respiratory distress"
5. [ ] Tap "Escalate Case"
6. [ ] Expected:
   - Success alert with case number `AHS-2026-XXXXX`
   - Navigate to Dashboard

---

### **Test 6: Traveler Features**

#### **Dashboard:**
1. [ ] Traveler: Login
2. [ ] View TravelerHomeScreen
3. [ ] Verify:
   - Welcome message with name
   - Current status card
   - Vitals grid (if health records exist)
   - Journey summary
4. [ ] Pull to refresh
5. [ ] Expected: Loading indicator, data refreshes

#### **Health Passport:**
1. [ ] Navigate to "Health Passport" tab
2. [ ] Verify:
   - QR code placeholder visible (TODO: real QR)
   - Status badge shows current status
   - Traveler info displayed
   - Usage instructions shown

#### **Journey Timeline:**
1. [ ] Navigate to "Journey Timeline" tab
2. [ ] Verify:
   - Temperature chart (if multiple checkpoints)
   - Vertical timeline with checkpoints
   - Color-coded status icons
   - Checkpoint details (temp, status, date)

#### **Wearable Sync:**
1. [ ] Navigate to "Wearable Sync" tab
2. [ ] Tap "Connect Device"
3. [ ] Expected: Status changes to "Connected"
4. [ ] Tap "Sync Data"
5. [ ] Expected: New reading added to history

#### **Profile:**
1. [ ] Navigate to "Profile" tab
2. [ ] Tap "Edit Profile"
3. [ ] Update full name
4. [ ] Tap "Save"
5. [ ] Expected: Success message, profile updated

---

### **Test 7: Error Handling**

#### **Network Error:**
1. [ ] Turn on airplane mode
2. [ ] Try to login or submit screening
3. [ ] Expected:
   - Offline banner slides down
   - Error alert: "Unable to connect. Please check your internet connection."
4. [ ] Turn off airplane mode
5. [ ] Expected: Offline banner slides up

#### **Validation Error:**
1. [ ] Agent: HealthEntryForm
2. [ ] Leave temperature empty
3. [ ] Tap "Submit Screening"
4. [ ] Expected: Validation error alert

#### **401 Unauthorized:**
1. [ ] Manually expire JWT token (dev tools or wait 24h)
2. [ ] Try to fetch profile
3. [ ] Expected:
   - Auto-refresh attempt
   - If refresh fails: Auto-logout → Login screen

---

### **Test 8: Steg Photo Upload** (Manual Backend Test)

Since mobile doesn't capture photos yet, test via backend directly:

```bash
# Test steg embed
curl -X POST "http://localhost:8000/api/v1/internal/steg/embed" \
  -H "X-Internal-Token: dev-internal-secret-token-12345" \
  -F "file=@test_photo.jpg" \
  -F "traveler_id=1247" \
  -F "pnr=AI302" \
  -F "health_record_id=1"

# Expected: File saved to steg_photos/1247/
```

```bash
# Test steg extract
curl -X POST "http://localhost:8000/api/v1/internal/steg/extract" \
  -H "X-Internal-Token: dev-internal-secret-token-12345" \
  -F "file=@steg_photos/1247/xxxxx.png"

# Expected: Extracted JSON with health data
```

---

## 🎯 SUCCESS CRITERIA

Phase 5 is complete when ALL tests pass:
- [x] Backend starts without errors
- [ ] PostgreSQL + Redis running
- [ ] Database migrations applied
- [ ] Swagger UI accessible
- [ ] Mobile app starts successfully
- [ ] Traveler OTP login works
- [ ] Agent OTP login works
- [ ] GREEN screening workflow completes
- [ ] AMBER screening workflow completes
- [ ] RED screening + escalation works
- [ ] Journey timeline displays data
- [ ] Wearable sync simulation works
- [ ] Profile update works
- [ ] Offline mode detected and handled
- [ ] Validation errors shown correctly
- [ ] 401 auto-refresh works
- [ ] Steg photo embed/extract works

---

## 🐛 TROUBLESHOOTING

### **Backend won't start:**
- Check PostgreSQL is running: `psql -U ahs_user -d aeroshield_db -h localhost`
- Check Redis is running: `redis-cli ping`
- Run migrations: `alembic upgrade head`
- Check `.env` file has correct DATABASE_URL

### **Mobile app crashes on start:**
- Clear cache: `cd mobile && npm start -- --reset-cache`
- Rebuild Android: `cd mobile/android && ./gradlew clean && cd .. && npm run android`
- Check Metro bundler is running

### **API returns 401:**
- Verify JWT token is valid
- Check token expiration (24h for access, 30d for refresh)
- Clear MMKV storage and re-login

### **Offline banner stuck:**
- Check device network connection
- Restart app
- Check NetInfo package is installed

---

## 📝 NOTES

**What We've Built:**
- Full-stack aviation health screening system
- 15 mobile screens across 2 roles
- ML-powered risk assessment
- Steganography for secure data embedding
- Professional medical-grade UI
- Comprehensive error handling
- Offline mode detection
- Type-safe end-to-end

**What's Left:**
- [ ] Install and test with real database
- [ ] Test all workflows end-to-end
- [ ] Add Redux Persist
- [ ] Install react-native-qrcode-svg
- [ ] Uncomment Vision Camera code
- [ ] Add haptic feedback
- [ ] Add loading skeletons
- [ ] App icon + splash screen
- [ ] Performance profiling
- [ ] Security audit
- [ ] Beta testing

---

*Last Updated: June 16, 2026*  
*Phase 5 Status: Setup Complete, Awaiting Database Setup for Full Testing*
