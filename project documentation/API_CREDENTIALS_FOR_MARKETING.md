# 🔐 AeroSwasthya - API Credentials & Configuration

**Date:** June 17, 2026  
**Recipient:** Gaurab Sir / Marketing Team  
**Classification:** 🚨 CONFIDENTIAL - DO NOT SHARE PUBLICLY 🚨

---

## ⚠️ IMPORTANT SECURITY NOTICE

**These API keys are ACTIVE and BILLABLE.**

**DO NOT:**
- ❌ Include in pitch deck slides
- ❌ Share in emails to external parties
- ❌ Post on websites or social media
- ❌ Commit to public GitHub repositories

**DO:**
- ✅ Store in password manager (1Password, LastPass)
- ✅ Share only via encrypted channels (Molsys internal Slack, encrypted email)
- ✅ Mention "API keys configured" in pitch (not the actual keys)

---

## 1️⃣ LIGHTNING AI STUDIO (Medical PDF Extraction)

**Service:** Lightning AI LLM API  
**Purpose:** Extract medical data from PDF documents  
**Status:** ✅ ACTIVE and operational

**API Key:**
```
136d6861-72e7-4eb5-ba55-c7b04a21937b
```

**Usage:**
- Model: Gemini Flash Lite (default)
- Cost: ~$0.02 per document extraction
- Current monthly spend: ~$15-$20 (prototype phase)

**Dashboard:** https://lightning.ai/studio  
**Documentation:** https://lightning.ai/docs

**Integration Location:** `app/services/medical_extraction_service.py`

---

## 2️⃣ NVIDIA API (Advanced ML - Optional)

**Service:** NVIDIA NGC API  
**Purpose:** Medical image analysis (future feature - not yet active)  
**Status:** ⏳ CONFIGURED but not in use

**API Key:**
```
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
```

**Potential Use Cases:**
- Analyze symptom photos (rashes, lesions)
- Advanced diagnostic imaging
- Real-time video analysis at checkpoints

**Cost:** Free tier (5,000 requests/month)  
**Dashboard:** https://catalog.ngc.nvidia.com/

**Note for Pitch:** Mention "NVIDIA AI integration planned" but not actively billing yet.

---

## 3️⃣ CLAUDE AI (Anthropic) - Health Questionnaire

**Service:** Claude Sonnet 4.5 API  
**Purpose:** Conversational AI health questionnaire  
**Status:** ✅ ACTIVE and operational

**API Key Status:**  
🔍 **API key is inherited from intern module (Molsys_Summarizer)**  
📧 **Action Required:** Check `Molsys_Summarizer/backend/.env` for Anthropic API key if needed for separate billing

**Usage:**
- Model: Claude Sonnet 4.5
- Cost: ~$0.015 per conversation (5-7 messages)
- Current monthly spend: ~$25-$30 (prototype phase)

**Dashboard:** https://console.anthropic.com/  
**Documentation:** https://docs.anthropic.com/

**Integration Location:** `app/services/questionnaire_service.py`

**Note:** If marketing needs to demonstrate Claude AI independently, we can provide separate API key for demo purposes.

---

## 4️⃣ GOOGLE GEMINI AI STUDIO (Alternative LLM)

**Service:** Google Generative AI (Gemini)  
**Purpose:** Backup LLM provider for medical extraction  
**Status:** ⚠️ NOT CURRENTLY CONFIGURED

**Access Required:**
1. Go to https://makersuite.google.com/app/apikey
2. Create API key (free tier: 60 requests/minute)
3. Add to `.env` as `GOOGLE_API_KEY=your_key_here`

**Use Case for Pitch:**
- "Multi-provider AI strategy (Lightning + Claude + Gemini)"
- Vendor diversification for reliability
- Cost optimization (Gemini free tier for prototyping)

**Cost:** Free tier available, then $0.50 per 1M tokens

---

## 5️⃣ TWILIO (SMS/OTP)

**Service:** Twilio Programmable SMS  
**Purpose:** Send OTP codes for user authentication  
**Status:** 🔴 NOT CONFIGURED (using mock OTP in development)

**Current Configuration:**
```
TWILIO_ACCOUNT_SID=your_twilio_account_sid_here
TWILIO_AUTH_TOKEN=your_twilio_auth_token_here
TWILIO_PHONE_NUMBER=+1234567890
```

**Action Required for Production:**
1. Create Twilio account: https://www.twilio.com/try-twilio
2. Get free trial ($15 credit)
3. Buy phone number ($1/month)
4. Replace credentials in `.env`

**Cost Estimate:**
- $0.0079 per SMS (India)
- 10,000 users/month = $79/month

**Current Workaround:** System accepts ANY 6-digit OTP code during development

---

## 6️⃣ WEARABLE DEVICE APIs (OAuth)

**Service:** Fitbit, Apple Health, Garmin, WHOOP  
**Purpose:** Sync real-time vitals from wearable devices  
**Status:** 🟡 MOCK OAUTH (synthetic data for prototype)

### **Current Implementation:**
- Mock OAuth flow generates synthetic tokens
- Simulated heart rate, SpO2, temperature data
- NO BILLING (not hitting real provider APIs)

### **For Production Deployment:**

**Fitbit API**
- Dashboard: https://dev.fitbit.com/apps
- OAuth Client ID + Secret required
- Cost: Free (up to 150 users), then $0.15/user/month

**Apple HealthKit**
- No API key needed (native iOS framework)
- Requires Apple Developer Program ($99/year)
- Cost: Free after developer membership

**Garmin Connect API**
- Dashboard: https://developer.garmin.com/
- OAuth credentials required
- Cost: Free for health applications

**WHOOP API**
- Dashboard: https://developer.whoop.com/
- Partnership required (not publicly available)
- Cost: Custom pricing

**Note for Pitch:**
"Wearable integration currently in prototype mode with synthetic data. Production deployment requires OAuth credentials from each provider (no additional API costs for Fitbit/Apple/Garmin)."

---

## 💰 COST BREAKDOWN (FOR PITCH DECK)

### **Current Monthly Costs (Prototype Phase):**
| Service | Status | Cost |
|---------|--------|------|
| Lightning AI | Active | $15-20 |
| Claude AI | Active | $25-30 |
| NVIDIA API | Inactive | $0 |
| Twilio | Mock | $0 |
| Wearables | Mock | $0 |
| **TOTAL** | | **~$50/month** |

### **Production Costs (10,000 travelers/month):**
| Service | Calculation | Monthly Cost |
|---------|-------------|--------------|
| Lightning AI (PDF) | 3,000 docs × $0.02 | $60 |
| Claude AI (Chat) | 5,000 chats × $0.015 | $75 |
| Twilio (OTP) | 10,000 SMS × $0.0079 | $79 |
| Wearable APIs | 2,000 users × $0.15 | $300 |
| **TOTAL** | | **$514/month** |

**Revenue:** 10,000 travelers × $5 = $50,000/month  
**Gross Margin:** 99% ($49,486 profit)

---

## 🎯 TALKING POINTS FOR PITCH

### **"What AI do you use?"**
**Answer:** "We use a multi-provider AI strategy:
- Lightning AI for medical document extraction
- Claude AI (Anthropic) for conversational health assessment
- Custom Random Forest ML model for risk scoring
- NVIDIA AI integration planned for advanced imaging"

### **"How much does AI cost?"**
**Answer:** "Current prototype phase: $50/month for unlimited testing. Production costs scale linearly at $0.05 per traveler - which is 100x cheaper than manual screening labor costs."

### **"Who owns the API keys?"**
**Answer:** "All API credentials are owned by Molsys and registered under info@molsys.in. We maintain full control and can migrate to client-owned accounts post-deployment if required."

### **"Is AI required for the system to work?"**
**Answer:** "No - the core health tracking, QR code system, and steganography work without AI. AI features (PDF extraction, chatbot, wearable analytics) are optional enhancements that can be disabled to reduce costs if needed."

---

## 📧 SECURE CREDENTIAL SHARING

**To share API keys with Gaurab Sir securely:**

### **Option 1: Molsys Internal Slack (Recommended)**
```
Direct message to Gaurab Sir with credentials
Slack has end-to-end encryption for DMs
```

### **Option 2: Password-Protected Document**
```
1. Save this file as PDF
2. Add password: "AeroSwasthya2026!"
3. Email to info@molsys.in with password in separate SMS
```

### **Option 3: 1Password Shared Vault**
```
Create "AeroSwasthya API Keys" vault
Share with Gaurab Sir's 1Password account
```

---

## 🔄 API KEY ROTATION PLAN

**For production deployment:**

1. **Rotate all keys 7 days before launch**
2. **Use environment-specific keys:**
   - Development: Current keys
   - Staging: Separate keys (rate-limited)
   - Production: New dedicated keys with monitoring

3. **Set up billing alerts:**
   - Lightning AI: $100/month threshold
   - Claude AI: $200/month threshold
   - Twilio: $150/month threshold

---

## 📞 SUPPORT CONTACTS

**Lightning AI Support:**
- Email: support@lightning.ai
- Docs: https://lightning.ai/docs

**Anthropic (Claude) Support:**
- Email: support@anthropic.com
- Docs: https://docs.anthropic.com/

**NVIDIA NGC Support:**
- Forum: https://forums.developer.nvidia.com/
- Docs: https://docs.nvidia.com/ngc/

**Twilio Support:**
- Phone: +1 (888) 908-9454
- Email: help@twilio.com

---

## ✅ CHECKLIST FOR MARKETING TEAM

**Before Pitch Delivery:**
- [ ] Confirm Lightning AI key is active (test PDF upload)
- [ ] Verify Claude AI chatbot works (test 1 conversation)
- [ ] Do NOT include actual API keys in pitch slides
- [ ] Mention "API integrations configured and operational" only
- [ ] Prepare demo video showing features (without exposing keys)

**During Pitch:**
- [ ] Show Swagger UI (http://localhost:8000/api/docs) live demo
- [ ] Demonstrate PDF extraction without showing API request logs
- [ ] Highlight "multi-provider AI strategy" as competitive advantage

**After Pitch (if client interested):**
- [ ] Offer to transfer API keys to client-owned accounts
- [ ] Provide cost calculator spreadsheet (travelers → monthly AI costs)
- [ ] Set up dedicated production environment with new keys

---

**Document Prepared By:** Aman (AeroSwasthya Developer)  
**Shared With:** Gaurab Sir / Molsys Marketing Team  
**Date:** June 17, 2026  
**Classification:** 🔐 CONFIDENTIAL

**Reminder:** Delete this file from email after saving to secure location!

---

## 🎬 DEMO VIDEO SCRIPT (NO API KEYS SHOWN)

**For marketing team creating demo video:**

**Scene: PDF Medical Extraction**
- Show: File upload interface
- Show: "Processing..." animation
- Show: Extracted data appears in form
- **DO NOT SHOW:** Network logs, API request headers, or Lightning AI dashboard

**Scene: AI Health Questionnaire**
- Show: Chat interface with questions
- Show: Traveler typing responses
- Show: AI generating pre-filled form
- **DO NOT SHOW:** Claude API console or request inspector

**Safe Approach:** Record screen with developer tools CLOSED in browser.

---

**END OF CREDENTIALS DOCUMENT**

🔒 **Keep this document secure!** 🔒
