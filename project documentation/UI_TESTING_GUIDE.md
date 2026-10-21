# 🧪 AeroHealth Sentinel - Complete UI Testing Guide

**Date:** June 17, 2026  
**Backend Status:** ✅ 100% Complete  
**Purpose:** Step-by-step guide to test all features end-to-end

---

## 📋 **TABLE OF CONTENTS**

1. [Prerequisites](#prerequisites)
2. [Starting the Backend](#starting-the-backend)
3. [Starting the Mobile App](#starting-the-mobile-app)
4. [Testing Checklist](#testing-checklist)
5. [Feature-by-Feature Testing](#feature-by-feature-testing)
6. [Common Errors & Solutions](#common-errors--solutions)
7. [Test Data](#test-data)

---

## 1️⃣ **PREREQUISITES**

### **Before You Start:**

- [ ] PostgreSQL is running (check: `psql -U ahs_user -d aeroshield_db`)
- [ ] Redis is running (check: `redis-cli ping` → should return `PONG`)
- [ ] Python virtual environment activated
- [ ] Node modules installed in mobile app
- [ ] Test phone/emulator is ready

### **Database Setup:**

**⚠️ IMPORTANT: PostgreSQL runs in Docker, not locally!**

```bash
# 1. Check if PostgreSQL container is running
docker ps | grep postgres

# Expected output:
# aerohealth-postgres   postgres:15-alpine   Up   0.0.0.0:5432->5432/tcp

# If not running:
docker start aerohealth-postgres

# 2. Run migrations
cd C:\Users\hp\OneDrive\Desktop\Aviation
source venv/Scripts/activate
alembic upgrade head

# Expected output:
# INFO  [alembic.runtime.migration] Running upgrade 471c0df58c32 -> 5f2e8a9b1c4d, add steg_jobs and config tables
# INFO  [alembic.runtime.migration] Running upgrade 5f2e8a9b1c4d -> 6a3b7c8d2e1f, add wearable provider and oauth fields

# 3. Verify tables exist (using Docker exec, NOT psql directly)
docker exec -it aerohealth-postgres psql -U ahs_user -d aeroshield_db -c "\dt"

# Should show 16 tables:
# - users, checkpoints, health_records, alerts, cases
# - icd10_mappings, wearable_readings, audit_logs
# - steganography_blobs
# - medical_documents, risk_breakdowns, questionnaire_chats
# - steg_jobs, steg_config

# 4. If backend logs show "✅ Database connected" - PostgreSQL is working!
# You DON'T need psql installed on Windows.
```

**Common PostgreSQL Issues:**

❌ **"psql: command not found"**
- **Cause:** PostgreSQL CLI tools not installed in Windows PATH
- **Impact:** NONE! Backend connects via Docker directly
- **Fix:** Not needed - use `docker exec -it aerohealth-postgres psql` instead

❌ **"Connection refused" during migration**
- **Cause:** PostgreSQL container not running
- **Check:** `docker ps | grep postgres`
- **Fix:** `docker start aerohealth-postgres`

### **Redis Setup:**

**⚠️ IMPORTANT: Redis runs in Docker, not locally!**

```bash
# 1. Check if Redis container exists and is running
docker ps -a | grep redis

# Expected output (if healthy):
# aerohealth-redis   redis:7-alpine   "docker-entrypoint..."   Up   0.0.0.0:6379->6379/tcp

# 2. If port mapping is missing (shows "6379/tcp" instead of "0.0.0.0:6379->6379/tcp"):
# STOP and REMOVE old container:
docker stop <container_name>
docker rm <container_name>

# 3. Create new Redis container with CORRECT port mapping:
docker run -d --name aerohealth-redis -p 6379:6379 redis:7-alpine

# 4. Test connection FROM WINDOWS (not inside Docker):
docker exec -it aerohealth-redis redis-cli ping
# Should return: PONG

# 5. Test from Windows command line (if redis-cli installed):
redis-cli ping
# Should return: PONG
# (If command not found, that's OK - FastAPI can still connect)
```

**Common Redis Issues:**

❌ **"redis: unhealthy" in health check**
- **Cause:** Redis container exists but port 6379 is NOT exposed to Windows
- **Check:** `docker ps` shows `6379/tcp` instead of `0.0.0.0:6379->6379/tcp`
- **Fix:** Recreate container with `-p 6379:6379` flag (see commands above)

❌ **"redis-cli: command not found"**
- **Cause:** Redis CLI tools not installed in Windows PATH
- **Impact:** NONE! This doesn't affect backend connectivity
- **Fix:** Not needed - use `docker exec -it aerohealth-redis redis-cli` instead

---

## 2️⃣ **STARTING THE BACKEND**

### **Step 1: Activate Environment**

```bash
cd C:\Users\hp\OneDrive\Desktop\Aviation
source venv/Scripts/activate
```

### **Step 2: Start FastAPI Server**

```bash
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

### **Expected Output:**

```
INFO:     Uvicorn running on http://0.0.0.0:8000 (Press CTRL+C to quit)
INFO:     Started reloader process
INFO:     Started server process
INFO:     Waiting for application startup.
INFO:     🚀 Starting AeroHealth Sentinel API...
INFO:     ✅ Redis connected
INFO:     ✅ Database connected
INFO:     🌍 Environment: development
INFO:     ✅ API is ready to accept requests
INFO:     Application startup complete.
```

### **Step 3: Verify Backend Health**

Open browser: http://localhost:8000/health

**Expected Response:**
```json
{
  "status": "healthy",
  "redis": "healthy",
  "database": "healthy"
}
```

**❌ If you get "degraded" status:**
```json
{
  "status": "degraded",
  "redis": "unhealthy",
  "database": "healthy"
}
```

**This means Redis port is NOT exposed!** Follow Redis Setup section above to fix.

### **Step 4: Open Swagger UI**

**⚠️ CORRECT URL:** http://localhost:8000/api/docs (NOT `/docs`)

Open browser: http://localhost:8000/api/docs

**Verify these endpoint groups exist:**
- ✅ Authentication (6 endpoints)
- ✅ ICD-10 (3 endpoints)
- ✅ Checkpoint (4 endpoints)
- ✅ Wearable Integration (9 endpoints)
- ✅ Admin (3 endpoints)
- ✅ Medical Extraction (4 endpoints)
- ✅ AI Questionnaire (3 endpoints)
- ✅ Steganography - INTERNAL ONLY (8 endpoints)

**Total: 38 endpoints**

---

## 3️⃣ **STARTING THE MOBILE APP**

### **Step 1: Navigate to Mobile Directory**

```bash
cd C:\Users\hp\OneDrive\Desktop\Aviation\mobile
```

### **Step 2: Install Dependencies (First Time Only)**

```bash
npm install
# or
yarn install
```

### **Step 3: Start Expo Development Server**

```bash
npm start
# or
expo start
```

### **Expected Output:**

```
Starting Metro Bundler
Metro waiting on exp://192.168.1.xxx:19000
› Scan the QR code above with Expo Go (Android) or Camera app (iOS)
› Press a │ open Android
› Press i │ open iOS simulator
› Press w │ open web
```

### **Step 4: Open App on Device**

**Option A: Physical Device**
1. Install **Expo Go** app from Play Store/App Store
2. Scan QR code with Expo Go (Android) or Camera (iOS)

**Option B: Emulator**
1. Press `a` for Android emulator
2. Press `i` for iOS simulator
3. Press `w` for web browser

### **Step 5: Verify API Connection**

Check mobile app console logs for:
```
API Base URL: http://192.168.1.xxx:8000
Backend Health: {"status":"healthy"}
```

**⚠️ IMPORTANT:** If using physical device, update API URL:
```javascript
// mobile/src/config/api.ts
const API_BASE_URL = "http://YOUR_COMPUTER_IP:8000";
// NOT localhost (won't work on physical device)
```

---

## 4️⃣ **TESTING CHECKLIST**

### **Overall Status Tracker**

| Feature | Status | Issues Found | Fixed |
|---------|--------|--------------|-------|
| 1. Authentication | ⬜ | | |
| 2. Admin Dashboard | ⬜ | | |
| 3. Checkpoint Screening | ⬜ | | |
| 4. PDF Medical Upload | ⬜ | | |
| 5. AI Questionnaire Chat | ⬜ | | |
| 6. Dual Risk Scoring | ⬜ | | |
| 7. Wearable Mock OAuth | ⬜ | | |
| 8. Alert System | ⬜ | | |
| 9. Case Management | ⬜ | | |
| 10. Steganography | ⬜ | | |

**Legend:**
- ⬜ Not Started
- 🔄 In Progress
- ✅ Passed
- ❌ Failed

---

## 5️⃣ **FEATURE-BY-FEATURE TESTING**

---

### **TEST 1: AUTHENTICATION SYSTEM**

#### **1.1 User Registration (Traveler)**

**Steps:**
1. Open mobile app
2. Tap "Register" or "Sign Up"
3. Enter details:
   - Phone: `+919876543210`
   - Full Name: `Test Traveler`
   - Email: `test@traveler.com`
   - Role: TRAVELER
4. Tap "Send OTP"
5. Enter OTP: `123456` (test OTP)
6. Tap "Verify & Register"

**Expected Result:**
- ✅ User registered successfully
- ✅ JWT token received
- ✅ Redirected to Traveler Dashboard

**Check Backend Logs:**
```
INFO: 📥 POST /api/v1/auth/register - Client: 192.168.1.xxx
INFO: 📤 POST /api/v1/auth/register - Status: 201
```

**❌ If Failed:**
- Check error message in app
- Check backend console for stack trace
- Verify database connection: `psql -U ahs_user -d aeroshield_db -c "SELECT * FROM users;"`

---

#### **1.2 User Registration (Agent)**

**Steps:**
1. Logout from traveler account
2. Tap "Register"
3. Enter details:
   - Phone: `+919876543211`
   - Full Name: `Test Agent`
   - Email: `test@agent.com`
   - Role: AGENT
4. Complete OTP flow

**Expected Result:**
- ✅ Agent registered successfully
- ✅ Redirected to Agent Dashboard (different UI)

---

#### **1.3 Login Flow**

**Steps:**
1. Logout
2. Tap "Login"
3. Enter phone: `+919876543210`
4. Tap "Send OTP"
5. Enter OTP: `123456`
6. Tap "Login"

**Expected Result:**
- ✅ Login successful
- ✅ Dashboard loads

**❌ Common Errors:**
- "Invalid OTP" → OTP service not working, check Twilio config in .env
- "User not found" → Database issue, check users table
- "Network Error" → Backend not running or wrong API URL

---

### **TEST 2: ADMIN DASHBOARD**

#### **2.1 Create Admin User (Backend)**

**Run this in backend terminal:**
```bash
# Open Python shell
python

# Execute:
from app.core.database import AsyncSession, engine
from app.models.db_models import User, UserRole
from sqlalchemy.ext.asyncio import AsyncSession
import asyncio

async def create_admin():
    async with AsyncSession(engine) as db:
        admin = User(
            phone="+919876543299",
            role=UserRole.ADMIN,
            full_name="Admin User",
            email="admin@aerohealth.com",
            is_active=True
        )
        db.add(admin)
        await db.commit()
        print(f"Admin created with ID: {admin.id}")

asyncio.run(create_admin())
```

#### **2.2 Login as Admin**

**Steps:**
1. Login with phone: `+919876543299`
2. Complete OTP
3. Should see **Admin Dashboard**

**Expected Dashboard Sections:**
- ✅ Total Users Count
- ✅ Total Screenings Count
- ✅ Active Alerts Count
- ✅ Open Cases Count
- ✅ Recent Activities List

#### **2.3 Test Dashboard Metrics**

**API Test (Postman/Swagger):**

```bash
# Get JWT token first by logging in
# Then:
GET http://localhost:8000/api/v1/admin/dashboard
Authorization: Bearer <admin_jwt_token>
```

**Expected Response:**
```json
{
  "overview": {
    "total_users": 2,
    "total_travelers": 1,
    "total_agents": 1,
    "total_screenings": 0,
    "active_alerts": 0,
    "open_cases": 0
  },
  "recent_screenings": [],
  "recent_alerts": [],
  "recent_cases": []
}
```

**❌ If Failed:**
- "403 Forbidden" → User is not ADMIN role
- "500 Internal Server Error" → Check backend logs for SQL errors

---

### **TEST 3: CHECKPOINT HEALTH SCREENING**

#### **3.1 Agent Creates Health Entry (Manual)**

**Steps (Mobile App - Agent Account):**
1. Login as Agent
2. Navigate to "Checkpoint Screening"
3. Tap "New Screening"
4. Select Traveler: Search `+919876543210`
5. Select Checkpoint: "Delhi Airport - Arrival"
6. Fill form:
   - PNR: `ABC123`
   - Temperature: `37.2°C`
   - Heart Rate: `85 bpm`
   - Oxygen Saturation: `97%`
   - Weight: `70 kg`
   - Blood Pressure: `120/80`
7. Select Symptoms:
   - ✅ Fever
   - ✅ Cough
   - ❌ Headache
8. Swab Test: `NEGATIVE`
9. Notes: "Mild symptoms, monitoring required"
10. Tap "Submit Screening"

**Expected Result:**
- ✅ Screening submitted successfully
- ✅ Risk score calculated (ML + Rules)
- ✅ Status determined (GREEN/AMBER/RED)
- ✅ Alert triggered if AMBER/RED
- ✅ Case auto-created if RED

**Backend Logs to Check:**
```
INFO: 📥 POST /api/v1/checkpoint/submit - Client: 192.168.1.xxx
INFO: ML Risk Score: 0.35
INFO: Rule Risk Score: 45
INFO: Final Risk Score: 0.39
INFO: Checkpoint Status: AMBER
INFO: Alert triggered: AMBER_ALERT
INFO: 📤 POST /api/v1/checkpoint/submit - Status: 200
```

**Check Database:**
```sql
-- Verify health record created
SELECT * FROM health_records ORDER BY created_at DESC LIMIT 1;

-- Verify risk breakdown (dual scoring)
SELECT * FROM risk_breakdowns ORDER BY created_at DESC LIMIT 1;

-- Verify alert if AMBER/RED
SELECT * FROM alerts ORDER BY created_at DESC LIMIT 1;
```

---

### **TEST 4: PDF MEDICAL EXTRACTION & AUTO-FILL**

#### **4.1 Prepare Test PDF**

**Create a test medical report PDF with this content:**

```
BLOOD TEST REPORT
Patient: Test Traveler
Date: 2026-06-15

VITALS:
Temperature: 38.5°C
Heart Rate: 95 bpm
Blood Pressure: 130/85 mmHg
SpO2: 95%

LAB RESULTS:
Hemoglobin: 12.5 g/dL
Platelets: 95,000/μL
WBC Count: 11,000/μL

SYMPTOMS:
- High fever since 2 days
- Body ache
- Mild cough

TRAVEL HISTORY:
Recent travel to Congo (7 days ago)

DIAGNOSIS: Suspected viral infection. Monitor closely.
```

Save as: `test_medical_report.pdf`

#### **4.2 Upload PDF (Agent)**

**Steps:**
1. Login as Agent
2. Navigate to "Medical Documents"
3. Select Traveler: `Test Traveler (+919876543210)`
4. Tap "Upload Medical Report"
5. Select `test_medical_report.pdf`
6. Tap "Upload"

**Expected Result:**
- ✅ File uploaded successfully
- ✅ Shows "Extraction in progress..." (background task)
- ✅ After 10-30 seconds: Status changes to "Extraction Complete"

**Backend Logs:**
```
INFO: Medical document uploaded: <file_id> by agent <agent_id> for traveler <traveler_id>
INFO: Background task started for document extraction
INFO: Processing PDF: test_medical_report.pdf
INFO: LLM extraction completed: 1234 tokens used
INFO: Preliminary risk calculated: 68/100 (HIGH)
INFO: Clinical summary generated
INFO: Airport summary generated
INFO: Extraction status updated to SUCCESS
```

#### **4.3 View Extracted Data**

**Steps:**
1. Tap on the uploaded document
2. View "Extraction Results" page

**Expected Sections:**
- ✅ **Patient Name:** Test Traveler
- ✅ **Vitals:** Temp 38.5°C, HR 95, SpO2 95%
- ✅ **Symptoms:** Fever, Body ache, Cough
- ✅ **Lab Results:** Low platelets (95k), elevated WBC
- ✅ **Travel History:** Congo (high-risk)
- ✅ **Preliminary Risk:** 68/100 - HIGH
- ✅ **Clinical Summary:** AI-generated summary
- ✅ **Airport Summary:** Short version for quick review

#### **4.4 Test Auto-Fill Feature**

**Steps:**
1. From extraction results, tap "Auto-Fill Health Form"
2. Should navigate to Health Entry Form
3. Form should be **pre-filled** with:
   - Temperature: `38.5`
   - Heart Rate: `95`
   - Oxygen Saturation: `95`
   - Symptoms: ✅ Fever, ✅ Body Ache, ✅ Cough (checked)
   - Notes: "Extracted from medical report: Suspected viral infection..."

**Expected Result:**
- ✅ All fields auto-filled correctly
- ✅ Agent can review and edit if needed
- ✅ Tap "Submit" to create health record with extracted data

**❌ If Failed:**
- PDF extraction status = "FAILED" → Check Lightning AI API key in .env
- "LLM timeout" → Lightning API down or slow network
- Extracted data is null → PDF format not recognized, check pdf_processor.py logs
- Auto-fill shows empty → Check get_autofill_data() endpoint

**API Test:**
```bash
GET http://localhost:8000/api/v1/medical/traveler/{traveler_id}/autofill
Authorization: Bearer <agent_jwt_token>

# Expected:
{
  "has_medical_document": true,
  "temperature": 38.5,
  "heart_rate": 95,
  "oxygen_saturation": 95,
  "symptoms": {
    "fever": true,
    "cough": true,
    "body_ache": true
  },
  "notes_suggestion": "Extracted from medical report: Suspected viral infection..."
}
```

---

### **TEST 5: AI QUESTIONNAIRE CHAT**

#### **5.1 Start Health Screening Chat (Traveler)**

**Steps:**
1. Login as Traveler
2. Navigate to "Self-Assessment" tab
3. Tap "Start Health Screening"

**Expected Result:**
- ✅ AI greets traveler
- ✅ First question appears:
  ```
  Hello! I'll help you complete your health screening. 
  Let's start with some basic questions.
  
  Have you traveled internationally in the last 14 days?
  ```

**Backend Logs:**
```
INFO: Questionnaire started: <chat_id> for traveler <traveler_id>
INFO: LLM response generated: 250 tokens
```

#### **5.2 Answer Questions**

**Conversation Flow:**

**Traveler:** "Yes, I traveled to Uganda last week"

**AI:** "Thank you. Did you experience any fever or elevated temperature during or after your trip?"

**Traveler:** "Yes, I had a fever of 39°C yesterday"

**AI:** "I see. That's important information. Do you currently have any of these symptoms: headache, muscle pain, fatigue, or bleeding?"

**Traveler:** "I have a headache and muscle pain"

**AI:** "Have you been in contact with anyone who was sick during your trip?"

**Traveler:** "Yes, my colleague was sick with similar symptoms"

**AI:** "Did you visit any healthcare facilities, attend funerals, or have contact with wildlife in Uganda?"

**Traveler:** "No, none of those"

**AI:** "Thank you for providing this information. Based on your symptoms and travel history, your preliminary risk score is HIGH (75/100). You should proceed to the health checkpoint immediately for further evaluation. [QUESTIONNAIRE_COMPLETE]"

#### **5.3 Verify Real-Time Risk Calculation**

**Expected Behavior:**
- ✅ After each message, risk score updates
- ✅ Risk level changes: LOW → MODERATE → HIGH
- ✅ UI shows risk badge with color:
  - 🟢 GREEN (0-25): LOW
  - 🟡 YELLOW (26-50): MODERATE
  - 🟠 ORANGE (51-75): HIGH
  - 🔴 RED (76-100): CRITICAL

**Backend Database Check:**
```sql
SELECT * FROM questionnaire_chats WHERE status = 'completed' ORDER BY created_at DESC LIMIT 1;

-- Check extracted_data field (JSON):
{
  "travel_and_exposure": {
    "recent_travel": "Uganda",
    "high_risk_area": true
  },
  "real_time_iot_vitals": {
    "temperature": 39.0
  },
  "active_symptoms": {
    "fever": true,
    "headache": true,
    "muscle_pain": true
  }
}

-- Check risk_history (JSON array):
[
  {"message_index": 2, "risk_score": 15, "risk_level": "LOW"},
  {"message_index": 4, "risk_score": 45, "risk_level": "MODERATE"},
  {"message_index": 8, "risk_score": 75, "risk_level": "HIGH"}
]
```

#### **5.4 Test Flagging for Review**

**Expected:**
- ✅ If risk_level = HIGH or CRITICAL
- ✅ `flagged_for_review` = true in database
- ✅ Admin dashboard shows "Flagged Questionnaires" section
- ✅ Agent can review chat history

**❌ If Failed:**
- AI doesn't respond → Check Lightning AI API key
- Risk score stays at 0 → Risk calculation not triggered, check calculate_risk() function
- Extracted data is null → LLM not returning JSON block, check extract_questionnaire_data()
- Chat freezes → Check backend logs for timeout errors

**API Test:**
```bash
# Start chat
POST http://localhost:8000/api/v1/questionnaire/start
Authorization: Bearer <traveler_jwt_token>

# Send message
POST http://localhost:8000/api/v1/questionnaire/message
{
  "chat_id": "<chat_id_from_start>",
  "message": "Yes, I traveled to Uganda"
}

# Get chat history
GET http://localhost:8000/api/v1/questionnaire/<chat_id>
```

---

### **TEST 6: DUAL RISK SCORING DISPLAY**

#### **6.1 Create Health Record with Dual Risk**

**Steps:**
1. Create a health screening (Test 3)
2. Navigate to "Risk Details" page

**Expected Display:**

```
┌─────────────────────────────────────┐
│      DUAL RISK ASSESSMENT           │
├─────────────────────────────────────┤
│ Final Risk Score: 0.45              │
│ Final Risk Level: MODERATE 🟡       │
│ Confidence: HIGH ✅                 │
├─────────────────────────────────────┤
│ ML MODEL (Random Forest)            │
│ Score: 0.42 (42%)                   │
│ Level: MODERATE                     │
│ Confidence: 0.85                    │
│                                     │
│ Feature Importances:                │
│ - Temperature: 0.35                 │
│ - Travel History: 0.28              │
│ - Symptoms: 0.22                    │
│ - Lab Results: 0.15                 │
├─────────────────────────────────────┤
│ RULE ENGINE (Deterministic)         │
│ Score: 50/100                       │
│ Level: MODERATE                     │
│ Color: AMBER 🟠                     │
│                                     │
│ Points Breakdown:                   │
│ + High fever (>38.5°C): +20 pts    │
│ + High-risk transit: +30 pts       │
│ + Low SpO2 (<92%): 0 pts           │
│ + Low platelets: 0 pts             │
│                                     │
│ Recommendations:                    │
│ - Monitor temperature every 2h      │
│ - Restrict travel to high-risk zones│
│ - Schedule follow-up in 24h         │
├─────────────────────────────────────┤
│ AGREEMENT METRICS                   │
│ Models Agree: ✅ Yes                │
│ Score Difference: 0.08 (8%)         │
│ Confidence Level: HIGH              │
├─────────────────────────────────────┤
│ FINAL CALCULATION                   │
│ = (ML × 60%) + (Rules × 40%)       │
│ = (0.42 × 0.6) + (0.50 × 0.4)     │
│ = 0.252 + 0.200 = 0.452            │
└─────────────────────────────────────┘
```

#### **6.2 Verify Database Record**

```sql
SELECT * FROM risk_breakdowns ORDER BY created_at DESC LIMIT 1;

-- Check fields:
-- ml_risk_score, ml_risk_level, ml_breakdown
-- rule_risk_score, rule_risk_level, rule_breakdown
-- final_risk_score, final_risk_level
-- models_agree, confidence_level, score_difference
```

---

### **TEST 7: WEARABLE MOCK OAUTH**

#### **7.1 Connect Fitbit (Mock)**

**Steps:**
1. Login as Traveler
2. Navigate to "Wearables" tab
3. Tap "Connect Device"
4. Select "Fitbit"
5. See mock OAuth screen:
   ```
   Connect Fitbit
   
   This is a mock OAuth flow for prototyping.
   In production, you'll be redirected to Fitbit's authorization page.
   
   [Authorize Connection]
   ```
6. Tap "Authorize Connection"

**Expected Result:**
- ✅ Shows "Connecting..." loader
- ✅ Calls `/wearable/connect/FITBIT`
- ✅ Returns mock auth URL
- ✅ Automatically calls `/wearable/callback` with state token
- ✅ Shows "Fitbit Connected Successfully! ✅"
- ✅ Displays device info:
  ```
  Provider: FITBIT
  Device ID: fitbit_device_123
  Status: Connected 🟢
  Token Expires: 2026-08-16
  ```

**Backend Logs:**
```
INFO: Mock OAuth initiated: FITBIT for traveler <traveler_id>
INFO: State token generated: <uuid>
INFO: OAuth callback processed successfully
INFO: Synthetic access token created: mock_access_<hash>
INFO: Wearable connection saved to database
```

#### **7.2 View Connected Devices**

**Steps:**
1. Navigate to "Wearables" → "My Devices"

**Expected Display:**
```
┌─────────────────────────────────────┐
│     CONNECTED DEVICES               │
├─────────────────────────────────────┤
│ 🟢 Fitbit                           │
│    Device ID: fitbit_device_123     │
│    Connected: 2026-06-17 00:30      │
│    Token Expires: 60 days           │
│    [Disconnect]                     │
└─────────────────────────────────────┘
```

#### **7.3 Connect Multiple Providers**

**Repeat Test 7.1 for:**
- ✅ Apple Health
- ✅ Garmin
- ✅ WHOOP

**Expected:** All 4 providers shown in "My Devices" list

#### **7.4 Disconnect Device**

**Steps:**
1. Tap "Disconnect" on Fitbit
2. Confirm "Are you sure?"
3. Tap "Yes, Disconnect"

**Expected Result:**
- ✅ "Fitbit disconnected successfully"
- ✅ Removed from devices list
- ✅ All readings deleted from database

**Database Check:**
```sql
SELECT * FROM wearable_readings WHERE provider = 'FITBIT';
-- Should return 0 rows after disconnect
```

---

### **TEST 8: ALERT SYSTEM**

#### **8.1 Trigger AMBER Alert**

**Steps:**
1. Create health screening with:
   - Temperature: `38.5°C` (high fever)
   - Recent travel: High-risk country
   - Symptoms: Fever + Cough
2. Submit screening

**Expected Result:**
- ✅ Risk score = AMBER (0.4-0.7)
- ✅ Alert auto-created
- ✅ Notification sent (if Firebase configured)
- ✅ Admin dashboard shows alert
- ✅ Agent at next checkpoint sees alert

**Database Check:**
```sql
SELECT * FROM alerts WHERE alert_type = 'AMBER_ALERT' ORDER BY created_at DESC LIMIT 1;

-- Fields:
-- traveler_id, health_record_id, alert_type, severity, message
-- notified_checkpoint_ids (JSON array of next checkpoints)
-- notification_status
```

#### **8.2 Trigger RED Alert**

**Steps:**
1. Create screening with:
   - Temperature: `39.5°C`
   - Swab Test: `POSITIVE`
   - ICD-10 Code: `A98.4` (Ebola)
   - Low platelets + High fever + Bleeding

**Expected Result:**
- ✅ Status = RED (CRITICAL)
- ✅ Alert severity = 5 (highest)
- ✅ **Case auto-created** (Test 9)
- ✅ Push notification sent
- ✅ Email alert sent (if configured)

---

### **TEST 9: CASE MANAGEMENT**

#### **9.1 Auto-Created Case (from RED Alert)**

**Steps:**
1. After RED alert triggered (Test 8.2)
2. Admin navigates to "Cases" section

**Expected Display:**
```
┌─────────────────────────────────────┐
│ Case #CASE-2026-001                 │
│ Status: OPEN 🔴                     │
│ Severity: 5 (CRITICAL)              │
│ Created: 2026-06-17 01:00           │
├─────────────────────────────────────┤
│ Traveler: Test Traveler             │
│ Phone: +919876543210                │
│ PNR: ABC123                         │
│                                     │
│ Alert: RED Alert - High Risk        │
│                                     │
│ Description:                        │
│ Critical health screening detected. │
│ Symptoms: High fever, bleeding.     │
│ Swab test: POSITIVE                 │
│ Travel: Recent high-risk area       │
│                                     │
│ [View Full Details]                 │
│ [Update Status]                     │
│ [Escalate to ICMR]                  │
└─────────────────────────────────────┘
```

#### **9.2 Update Case Status**

**Steps:**
1. Open case
2. Tap "Update Status"
3. Select: "UNDER_INVESTIGATION"
4. Add notes: "Traveler quarantined. Awaiting lab confirmation."
5. Tap "Save"

**Expected Result:**
- ✅ Status updated
- ✅ Notes saved
- ✅ Timestamp recorded

---

### **TEST 10: STEGANOGRAPHY QUEUE SYSTEM**

#### **10.1 Enqueue Embed Job (Backend Test)**

**Using Swagger UI:**

```
POST /api/v1/internal/steg/enqueue
Headers:
  X-Internal-Token: <your_internal_token_from_.env>

Body:
{
  "job_type": "EMBED",
  "traveler_id": 1,
  "health_record_id": 1,
  "payload": "ENCRYPTED_HEALTH_DATA_HERE",
  "image_url": "/path/to/traveler_photo.png",
  "priority": 8
}
```

**Expected Response:**
```json
{
  "job_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
  "status": "PENDING",
  "message": "Job enqueued successfully. Poll /status/{job_id} for progress."
}
```

#### **10.2 Check Job Status**

```
GET /api/v1/internal/steg/status/{job_id}
Headers:
  X-Internal-Token: <your_internal_token>
```

**Expected Response (Pending):**
```json
{
  "job_id": "a1b2c3d4-...",
  "job_type": "EMBED",
  "status": "PENDING",
  "progress": 0,
  "attempts": 0,
  "created_at": "2026-06-17T01:00:00"
}
```

**Expected Response (Completed):**
```json
{
  "job_id": "a1b2c3d4-...",
  "status": "COMPLETED",
  "progress": 100,
  "output_image_url": "/steg_images/steg_photo_123.png",
  "integrity_verified": true,
  "completed_at": "2026-06-17T01:00:15"
}
```

#### **10.3 Check Queue Stats**

```
GET /api/v1/internal/steg/queue/stats
Headers:
  X-Internal-Token: <your_internal_token>
```

**Expected Response:**
```json
{
  "queue_stats": {
    "queue_lengths": {
      "priority": 2,
      "regular": 5,
      "total": 7
    },
    "job_counts": {
      "pending": 7,
      "processing": 2,
      "completed": 45,
      "failed": 1
    }
  }
}
```

---

## 6️⃣ **COMMON ERRORS & SOLUTIONS**

### **Error 1: "Network Error" in Mobile App**

**Symptoms:**
- All API calls fail
- App shows "Cannot connect to server"

**Solutions:**
1. ✅ Check backend is running: `http://localhost:8000/health`
2. ✅ Check mobile API URL configuration:
   ```javascript
   // mobile/src/config/api.ts
   // On physical device, use computer IP, not localhost
   const API_BASE_URL = "http://192.168.1.XXX:8000";
   ```
3. ✅ Check firewall allows port 8000
4. ✅ Check both devices on same WiFi network

---

### **Error 2: "401 Unauthorized" on All Requests**

**Symptoms:**
- Login works
- All other endpoints return 401

**Solutions:**
1. ✅ Check JWT token is being sent:
   ```javascript
   // Check AsyncStorage has token
   const token = await AsyncStorage.getItem('jwt_token');
   console.log('Token:', token);
   ```
2. ✅ Check token expiry (default: 24 hours)
3. ✅ Check Authorization header format:
   ```
   Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
   ```
4. ✅ Backend logs should show decoded user_id

---

### **Error 3: "500 Internal Server Error"**

**Symptoms:**
- Specific endpoint crashes
- Backend shows stack trace

**Solutions:**
1. ✅ Check backend console for error details
2. ✅ Common causes:
   - Database connection lost → Restart PostgreSQL
   - Redis connection lost → Restart Redis
   - Missing environment variable → Check .env file
   - SQL syntax error → Check Alembic migrations
3. ✅ Check database tables exist:
   ```sql
   \dt
   ```

---

### **Error 4: PDF Extraction Fails**

**Symptoms:**
- Upload succeeds
- Status stays "pending" or changes to "failed"

**Solutions:**
1. ✅ Check Lightning AI API key in .env:
   ```
   LIGHTNING_API_KEY=136d6861-72e7-4eb5-ba55-c7b04a21937b
   ```
2. ✅ Check backend logs for LLM errors:
   ```
   ERROR: LLM API call failed: 401 Unauthorized
   ```
3. ✅ Test PDF is valid (not corrupted)
4. ✅ Check PyMuPDF (fitz) is installed:
   ```bash
   pip install PyMuPDF
   ```

---

### **Error 5: Redis Connection Failed**

**Symptoms:**
- Backend starts with "redis: unhealthy"
- Health check shows: `{"status": "degraded", "redis": "unhealthy"}`
- Wearable endpoints fail
- Queue system doesn't work

**Root Cause:**
Redis container is running BUT port 6379 is NOT exposed to Windows!

**Solutions:**

1. ✅ **Check Docker container port mapping:**
   ```bash
   docker ps | grep redis
   
   # ❌ WRONG (port not exposed):
   # aerohealth-redis   redis:7-alpine   Up   6379/tcp
   
   # ✅ CORRECT (port exposed):
   # aerohealth-redis   redis:7-alpine   Up   0.0.0.0:6379->6379/tcp
   ```

2. ✅ **If port mapping is missing, recreate container:**
   ```bash
   # Stop and remove old container
   docker stop aerohealth-redis
   docker rm aerohealth-redis
   
   # Create new container WITH port mapping
   docker run -d --name aerohealth-redis -p 6379:6379 redis:7-alpine
   ```

3. ✅ **Test connection:**
   ```bash
   # Test from inside Docker (always works if Redis is running)
   docker exec -it aerohealth-redis redis-cli ping
   # Should return: PONG
   
   # Test from Windows (only works if port is exposed)
   redis-cli ping
   # Should return: PONG
   # (If command not found, that's OK - backend can still connect)
   ```

4. ✅ **Verify backend health:**
   ```bash
   curl http://localhost:8000/health
   # Should show: "redis": "healthy"
   ```

5. ✅ **Check REDIS_URL in .env:**
   ```
   REDIS_URL=redis://localhost:6379/0
   ```

**Why This Happens:**
- Docker containers can run WITHOUT exposing ports
- When FastAPI runs on Windows (not in Docker), it needs port 6379 exposed
- The `-p 6379:6379` flag in `docker run` exposes the port

---

### **Error 6: Database Migration Errors**

**Symptoms:**
- "Table does not exist"
- "Column not found"

**Solutions:**
1. ✅ Run migrations:
   ```bash
   alembic upgrade head
   ```
2. ✅ Check migration history:
   ```bash
   alembic current
   alembic history
   ```
3. ✅ If stuck, reset database:
   ```bash
   # DANGER: Deletes all data!
   alembic downgrade base
   alembic upgrade head
   ```

---

### **Error 7: OTP Not Received**

**Symptoms:**
- User registers/logs in
- OTP never arrives

**Solutions:**
1. ✅ For testing, use hardcoded OTP: `123456`
2. ✅ Check Twilio credentials in .env:
   ```
   TWILIO_ACCOUNT_SID=...
   TWILIO_AUTH_TOKEN=...
   TWILIO_PHONE_NUMBER=...
   ```
3. ✅ Check Twilio account balance
4. ✅ Check backend logs for Twilio API errors

---

### **Error 8: npm install Fails (Peer Dependency Conflict)**

**Symptoms:**
```
npm error ERESOLVE unable to resolve dependency tree
npm error peer react-native@">=0.82.0" from react-native-screens
```

**Root Cause:**
Version mismatch between React Native and react-native-screens.

**Solutions:**

**Option 1: Use legacy flag (Quick Fix)**
```bash
npm install --legacy-peer-deps
```

**Option 2: Clean install (Recommended)**
```bash
npm cache clean --force
rm -rf node_modules
rm package-lock.json
npm install --legacy-peer-deps
```

**Option 3: If package.json already updated (should work now)**
```bash
rm -rf node_modules
rm package-lock.json
npm install
```

**Why This Happens:**
- `react-native-screens@4.25.2` requires React Native 0.82.0+
- Your project has React Native 0.76.x
- Solution: Use compatible version (3.34.0) or use `--legacy-peer-deps`

---

### **Error 9: Mobile App Crashes on Startup**

**Symptoms:**
- App opens and immediately closes
- Expo shows error screen

**Solutions:**
1. ✅ Check Metro bundler console for errors
2. ✅ Clear cache:
   ```bash
   expo start -c
   ```
3. ✅ Reinstall dependencies:
   ```bash
   rm -rf node_modules
   npm install --legacy-peer-deps
   ```
4. ✅ Check for syntax errors in recent changes

---

## 7️⃣ **TEST DATA**

### **Test Users**

| Role | Phone | Name | Email |
|------|-------|------|-------|
| TRAVELER | +919876543210 | Test Traveler | test@traveler.com |
| AGENT | +919876543211 | Test Agent | test@agent.com |
| ADMIN | +919876543299 | Admin User | admin@aerohealth.com |

**OTP for all:** `123456`

### **Test Checkpoints**

```sql
INSERT INTO checkpoints (code, name, type, location, is_active) VALUES
('DEL_ARR', 'Delhi Airport - Arrival', 'ARRIVAL', 'Delhi, India', true),
('DEL_DEP', 'Delhi Airport - Departure', 'DEPARTURE', 'Delhi, India', true),
('MUM_ARR', 'Mumbai Airport - Arrival', 'ARRIVAL', 'Mumbai, India', true);
```

### **Test PNRs**

- `ABC123` - Normal flight
- `XYZ789` - High-risk route
- `EBL001` - Ebola scenario

### **Test Symptoms Combinations**

**Scenario 1: Mild (GREEN)**
- Temperature: 37.0°C
- No symptoms
- No travel history
- Expected Risk: LOW (0-25)

**Scenario 2: Moderate (AMBER)**
- Temperature: 38.2°C
- Symptoms: Fever, Cough
- Recent travel: Nigeria
- Expected Risk: MODERATE (40-50)

**Scenario 3: High (RED)**
- Temperature: 39.5°C
- Symptoms: Fever, Bleeding, Headache
- Travel: Congo (7 days ago)
- Platelets: 85,000
- Expected Risk: CRITICAL (80+)

---

## 8️⃣ **SUCCESS CRITERIA**

### **Backend (100% Complete) ✅**
- [x] All 38 endpoints responding
- [x] Database: 16 tables created
- [x] Redis queue functional
- [x] Medical extraction working
- [x] AI questionnaire working
- [x] Dual risk scoring working
- [x] Mock OAuth working

### **Frontend (To Be Tested) 🧪**
- [ ] All screens render correctly
- [ ] API calls succeed
- [ ] Data displays properly
- [ ] Forms validate and submit
- [ ] Navigation works
- [ ] Error handling graceful
- [ ] Loading states shown
- [ ] Offline mode handles errors

---

## 9️⃣ **FINAL CHECKLIST**

Before declaring "UI Testing Complete":

- [ ] Tested on Android (physical device or emulator)
- [ ] Tested on iOS (physical device or simulator)
- [ ] All 10 features tested individually
- [ ] All common errors encountered and documented
- [ ] Database has sample data (users, screenings, alerts, cases)
- [ ] Backend logs reviewed for errors
- [ ] Performance is acceptable (no lag)
- [ ] Screenshots/screen recordings captured
- [ ] Issues documented in GitHub/Jira
- [ ] Ready for demo to stakeholders

---

## 🎉 **YOU'RE READY TO TEST!**

Follow this guide step-by-step. For each test:
1. ✅ Mark checkbox when completed
2. 📸 Take screenshots of success/failures
3. 📝 Document any bugs in separate issue tracker
4. 🔧 Fix critical bugs immediately
5. ⏭️ Note minor bugs for later

**Good luck! Your backend is solid, now let's make the UI shine!** ✨

---

**Questions? Check backend logs first, then review this guide. 90% of issues are:**
- Wrong API URL in mobile app
- PostgreSQL/Redis not running
- JWT token expired/missing
- Database migrations not run

**Debug flow:**
1. Check backend health: http://localhost:8000/health
2. Check backend logs for errors
3. Check mobile console for errors
4. Test endpoint in Swagger UI
5. If Swagger works but mobile fails → mobile issue
6. If Swagger fails → backend issue