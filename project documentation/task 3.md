# AeroHealth Sentinel — React Native Frontend Build Instructions
## Task 3 of 5 — Your Work Only

---

> **READ THIS FIRST — AGENT INSTRUCTIONS**
>
> You are building the complete React Native frontend for AeroHealth Sentinel.
> This is a medical-grade, government-facing health surveillance app.
> The design must communicate trust, authority, and clinical precision.
> Every screen must feel like a tool a health professional would trust with someone's life.
>
> RULES FOR THIS AGENT SESSION:
> - No code in this document. Read the screen descriptions and API contracts, then build.
> - Every screen must use the exact design system defined in Section 2.
> - Red (#F8635B) is used ONLY for danger, risk, and emergency. Never decorative.
> - All API calls hit the FastAPI backend built in Task 1.
> - Navigation structure is defined in Section 3. Follow it exactly.
> - Build screens in the order listed — each section depends on the previous.
> - After every section, run the app and verify the screen renders before moving on.

---

## SECTION 1 — PROJECT SETUP

### Step 1.1 — Initialize Project

Project name: `AeroHealthSentinel`
Framework: React Native CLI (not Expo — we need native camera and file access)
Language: TypeScript (strict mode)
Minimum OS: Android 10 (API 29), iOS 14

Run init command, then immediately set up the folder structure below.

### Step 1.2 — Folder Structure

**IMPORTANT:** Frontend lives in a separate `mobile/` directory at workspace root.
This keeps frontend completely isolated from backend code.

```
Aviation/                          ← Workspace root
├── app/                          ← Backend (FastAPI - already built in Task 1)
├── mobile/                       ← Frontend (NEW - React Native)
│   ├── android/                  ← Native Android code
│   ├── ios/                      ← Native iOS code
│   ├── src/
│   │   ├── api/
│   │   │   ├── client.ts              ← Axios instance with base URL + JWT interceptor
│   │   │   ├── auth.api.ts
│   │   │   ├── checkpoint.api.ts
│   │   │   ├── wearable.api.ts
│   │   │   ├── icd10.api.ts
│   │   │   ├── admin.api.ts
│   │   │   │   │   └── alerts.api.ts
│   │   │
│   │   ├── navigation/
│   │   │   ├── RootNavigator.tsx      ← Top-level: Auth stack vs App stack
│   │   │   ├── AuthNavigator.tsx      ← Onboarding + Login screens
│   │   │   ├── TravelerNavigator.tsx  ← Bottom tab navigator for traveler
│   │   │   │   │   └── AgentNavigator.tsx     ← Bottom tab navigator for agent
│   │   │
│   │   ├── screens/
│   │   │   ├── onboarding/
│   │   │   │   ├── SplashScreen.tsx
│   │   │   │   └── RoleSelectionScreen.tsx
│   │   │   ├── auth/
│   │   │   │   ├── PhoneInputScreen.tsx
│   │   │   │   └── OTPVerifyScreen.tsx
│   │   │   ├── traveler/
│   │   │   │   ├── TravelerHomeScreen.tsx
│   │   │   │   ├── HealthSelfieScreen.tsx
│   │   │   │   ├── HealthPassportScreen.tsx
│   │   │   │   ├── JourneyTimelineScreen.tsx
│   │   │   │   ├── WearableSyncScreen.tsx
│   │   │   │   └── NotificationsScreen.tsx
│   │   │   └── agent/
│   │   │       ├── AgentDashboardScreen.tsx
│   │   │       ├── QRScannerScreen.tsx
│   │   │       ├── HealthEntryFormScreen.tsx
│   │   │       ├── RiskDisplayScreen.tsx
│   │   │       └── CaseEscalationScreen.tsx
│   │   │
│   │   ├── components/
│   │   │   ├── common/
│   │   │   │   ├── AppButton.tsx
│   │   │   │   ├── AppCard.tsx
│   │   │   │   ├── AppInput.tsx
│   │   │   │   ├── AppBadge.tsx
│   │   │   │   ├── AppDivider.tsx
│   │   │   │   ├── AppLoader.tsx
│   │   │   │   ├── AppModal.tsx
│   │   │   │   ├── AppHeader.tsx
│   │   │   │   └── StatusBar.tsx
│   │   │   ├── health/
│   │   │   │   ├── RiskBadge.tsx          ← GREEN / AMBER / RED pill badge
│   │   │   │   ├── VitalCard.tsx          ← Single vital (temp, HR etc)
│   │   │   │   ├── CheckpointDot.tsx      ← Circle marker on journey timeline
│   │   │   │   ├── TrendChart.tsx         ← Line chart across 3 checkpoints
│   │   │   │   ├── SymptomToggle.tsx      ← Toggle button for symptom checklist
│   │   │   │   └── SwabResultBadge.tsx    ← POS / NEG / PENDING
│   │   │   └── layout/
│   │   │       ├── SafeScreen.tsx         ← SafeAreaView wrapper
│   │   │       └── ScrollScreen.tsx       ← ScrollView wrapper with safe area
│   │   │
│   │   ├── store/
│   │   │   ├── index.ts                   ← Redux store setup
│   │   │   ├── slices/
│   │   │   │   ├── authSlice.ts
│   │   │   │   ├── travelerSlice.ts
│   │   │   │   ├── agentSlice.ts
│   │   │   │   └── wearableSlice.ts
│   │   │   └── hooks.ts                   ← Typed useAppDispatch, useAppSelector
│   │   │
│   │   ├── hooks/
│   │   │   ├── useAuth.ts
│   │   │   ├── useJourney.ts
│   │   │   ├── useWearable.ts
│   │   │   └── useCheckpoint.ts
│   │   │
│   │   ├── utils/
│   │   │   ├── storage.ts                 ← MMKV wrappers for JWT (faster than AsyncStorage)
│   │   │   ├── formatters.ts              ← Date, temperature, risk level formatters
│   │   │   └── validators.ts              ← Phone number, OTP validators
│   │   │
│   │   ├── theme/
│   │   │   ├── colors.ts
│   │   │   ├── typography.ts
│   │   │   ├── spacing.ts
│   │   │   ├── shadows.ts
│   │   │   └── index.ts                   ← Re-exports everything
│   │   │
│   │   ├── types/
│   │   │   ├── auth.types.ts
│   │   │   ├── health.types.ts
│   │   │   ├── navigation.types.ts
│   │   │   └── api.types.ts
│   │   │
│   │   ├── App.tsx                        ← Root component
│   │   └── index.js                       ← Entry point
│   │
│   ├── package.json
│   ├── tsconfig.json
│   ├── tailwind.config.js                 ← NativeWind configuration
│   ├── metro.config.js
│   └── babel.config.js
│
├── project documentation/         ← Documentation folder (already exists)
├── steg_photos/                  ← Steg photos (backend - already exists)
└── venv/                         ← Python virtual environment (backend)
```

### Step 1.3 — Install All Packages

**IMPORTANT:** Use NativeWind (TailwindCSS for React Native) as the styling solution.
This provides professional, consistent styling with excellent performance.

```bash
# Core navigation
npm install @react-navigation/native @react-navigation/native-stack @react-navigation/bottom-tabs
npm install react-native-screens react-native-safe-area-context
npm install react-native-gesture-handler react-native-reanimated

# NativeWind (TailwindCSS for React Native) - RECOMMENDED
npm install nativewind
npm install --save-dev tailwindcss@3.3.2
npx tailwindcss init

# State management
npm install @reduxjs/toolkit react-redux redux-persist
npm install @react-native-async-storage/async-storage

# Networking
npm install axios

# Camera + QR (Vision Camera is modern, better maintained)
npm install react-native-vision-camera
npm install react-native-qrcode-svg
npm install vision-camera-code-scanner  # QR scanning plugin for Vision Camera

# Charts
npm install react-native-svg
npm install react-native-chart-kit  # Simpler than victory-native, better for medical vitals

# Animations
npm install react-native-reanimated
npm install lottie-react-native

# UI utilities
npm install react-native-vector-icons
npm install react-native-linear-gradient
npm install react-native-haptic-feedback

# Notifications
npm install @react-native-firebase/app
npm install @react-native-firebase/messaging

# Utilities
npm install react-native-device-info
npm install @react-native-community/netinfo  # For offline detection
npm install dayjs
npm install react-native-mmkv  # Faster alternative to AsyncStorage for sensitive data

# Image handling (for steg photos)
npm install react-native-fs  # File system access for steg photos
npm install react-native-image-picker  # Camera access with better controls
```

**Post-install steps:**
1. Run `npx pod-install` (iOS only)
2. Configure NativeWind in `tailwind.config.js`
3. Add camera permissions to `AndroidManifest.xml` and `Info.plist`
4. Configure Firebase for push notifications

### Step 1.4 — NativeWind Configuration

After installing packages, configure NativeWind (TailwindCSS for React Native):

**Create `mobile/tailwind.config.js`:**
```javascript
module.exports = {
  content: ['./App.{js,jsx,ts,tsx}', './src/**/*.{js,jsx,ts,tsx}'],
  theme: {
    extend: {
      colors: {
        'navy-dark': '#02172B',
        'navy-mid': '#04325A',
        'sky-blue': '#86B5FA',
        'coral-red': '#F8635B',
        'blush-white': '#FEECEB',
        'bg-main': '#071A2B',
        'surface': '#0D2640',
        'surface-elevated': '#132E4A',
        'border-color': '#1A3D5C',
        'risk-green': '#00C896',
        'risk-green-bg': '#003D2E',
        'risk-amber': '#F5A623',
        'risk-amber-bg': '#3D2800',
        'risk-red': '#F8635B',
        'risk-red-bg': '#3D0A07',
      },
      fontFamily: {
        'inter': ['Inter'],
        'mono': ['JetBrainsMono'],
      },
    },
  },
  plugins: [],
};
```

**Update `mobile/babel.config.js`:**
```javascript
module.exports = {
  presets: ['module:metro-react-native-babel-preset'],
  plugins: ['nativewind/babel'],
};
```

**Why NativeWind?**
- Same Tailwind syntax developers know and love
- Excellent performance (compiled at build time, not runtime)
- Type-safe with TypeScript autocomplete
- Consistent spacing/colors across entire app
- Professional standard for modern React Native apps

---

## SECTION 2 — DESIGN SYSTEM

### Step 2.1 — Color System (`theme/colors.ts`)

Define these exact values. No other colors are used anywhere in the app.

```
PRIMARY PALETTE (from uploaded brand image):
  Navy Dark:    #02172B   ← App bars, headers, primary backgrounds
  Navy Mid:     #04325A   ← Cards, secondary surfaces, active tabs
  Sky Blue:     #86B5FA   ← Interactive elements, highlights, progress indicators
  Coral Red:    #F8635B   ← DANGER ONLY: RED risk level, alerts, positive swab, errors
  Blush White:  #FEECEB   ← Soft backgrounds, empty states, light card fills

SYSTEM COLORS (derived from palette):
  Background:       #071A2B   ← Slightly darker than Navy Dark — main screen background
  Surface:          #0D2640   ← Cards, inputs, bottom sheets
  Surface Elevated: #132E4A   ← Modals, elevated cards
  Border:           #1A3D5C   ← Subtle dividers, input borders

TEXT COLORS:
  Text Primary:    #FFFFFF   ← All main text on dark backgrounds
  Text Secondary:  #86B5FA   ← Labels, subtitles, captions (Sky Blue for info hierarchy)
  Text Muted:      #5A7A9A   ← Timestamps, helper text, inactive states
  Text Danger:     #F8635B   ← Error messages, critical warnings ONLY

RISK LEVEL COLORS (these are locked — never use for any other purpose):
  Risk Green:       #00C896   ← CLEARED status
  Risk Green BG:    #003D2E   ← Green status card background
  Risk Amber:       #F5A623   ← WATCH / AMBER status
  Risk Amber BG:    #3D2800   ← Amber status card background
  Risk Red:         #F8635B   ← QUARANTINE / RED status (same as Coral Red)
  Risk Red BG:      #3D0A07   ← Red status card background (very dark, not alarming)

VITALS ACCENT COLORS:
  Temp Color:       #FF7043   ← Temperature readings
  HR Color:         #E91E8C   ← Heart rate readings
  RR Color:         #42A5F5   ← Respiration rate
  SPO2 Color:       #66BB6A   ← Blood oxygen
```

**Why this works for a health/emergency app:**
- Dark navy background reduces eye strain during long shifts for agents
- Sky Blue (#86B5FA) is calm and clinical — not alarming
- Coral Red is used sparingly — only when something truly dangerous is on screen
- Green/Amber/Red are industry-standard health traffic light colors
- The dark red background (#3D0A07) for RED status is serious but not panic-inducing

---

### Step 2.2 — Typography (`theme/typography.ts`)

```
FONT FAMILY:
  Display: Inter Bold / Inter ExtraBold     ← Risk scores, big numbers, headlines
  Body:    Inter Regular / Inter Medium     ← All body text, labels, descriptions
  Mono:    JetBrains Mono                   ← ICD-10 codes, technical values, PNR numbers

WHY INTER:
Inter is the standard for medical and government digital interfaces.
It was designed specifically for screens and has excellent legibility
at small sizes — critical for vitals display on mobile.

TYPE SCALE:
  Display XL:  32px Bold     ← Risk score number (the "82" in a risk card)
  Display L:   24px Bold     ← Screen titles
  Display M:   20px SemiBold ← Card titles, section headers
  Body L:      17px Regular  ← Primary body text
  Body M:      15px Regular  ← Secondary body, form labels
  Body S:      13px Regular  ← Captions, timestamps, helper text
  Mono M:      14px Mono     ← ICD-10 codes, PNR numbers
  Mono S:      12px Mono     ← Technical values, hex codes

LINE HEIGHT: 1.5× font size for all body text. 1.2× for display sizes.
LETTER SPACING: -0.3px for display. 0px for body. +0.5px for all-caps labels.
```

---

### Step 2.3 — Spacing System (`theme/spacing.ts`)

```
Base unit: 4px

xs:   4px
sm:   8px
md:   16px
lg:   24px
xl:   32px
xxl:  48px
xxxl: 64px

BORDER RADIUS:
  sm:  8px   ← Badges, chips, small elements
  md:  12px  ← Input fields, small cards
  lg:  16px  ← Main cards
  xl:  24px  ← Bottom sheets, modals
  full: 999px ← Pills, circular buttons

SHADOWS (for Surface elevation):
  level1: 0 2px 8px rgba(0,0,0,0.3)
  level2: 0 4px 16px rgba(0,0,0,0.4)
  level3: 0 8px 32px rgba(0,0,0,0.5)
```

---

### Step 2.4 — Component Design Specifications

#### AppButton
- Height: 52px
- Border radius: 12px
- Full width by default
- Variants:
  - `primary`: Sky Blue (#86B5FA) background, Navy Dark (#02172B) text
  - `secondary`: Transparent background, Sky Blue border (1.5px), Sky Blue text
  - `danger`: Coral Red (#F8635B) background, White text — use ONLY for irreversible danger actions (quarantine confirm, case escalate)
  - `ghost`: No border, no background — muted text — for "Cancel" type actions
- Loading state: replace label with ActivityIndicator (same color as text)
- Disabled state: 40% opacity

#### AppCard
- Background: Surface (#0D2640)
- Border radius: 16px
- Padding: 16px
- Optional left accent bar (4px wide, full height) — use risk color for health cards
- Shadow level1

#### AppInput
- Height: 56px
- Background: Surface (#0D2640)
- Border: 1.5px Border color (#1A3D5C)
- Border radius: 12px
- Focus state: Sky Blue (#86B5FA) border
- Error state: Coral Red (#F8635B) border + error text below
- Label sits above the input field (not placeholder — always visible)
- Padding: 16px horizontal

#### RiskBadge
- Pill shape (border radius: 999px)
- Padding: 6px 14px
- Font: 13px Bold uppercase letter spacing 0.5px
- GREEN: #00C896 text on #003D2E background
- AMBER: #F5A623 text on #3D2800 background
- RED: #F8635B text on #3D0A07 background — add a subtle pulsing glow animation ONLY for RED (1.5s loop, opacity 0.6→1.0)

#### VitalCard
- Small square card (width: 48% of screen, square-ish ratio)
- Icon at top (MaterialCommunityIcons)
- Large number in center (Display XL, colored per vital type)
- Unit label below (Body S, muted)
- Vital name at bottom (Body S, secondary)
- Background: Surface Elevated (#132E4A)

---

## SECTION 3 — NAVIGATION ARCHITECTURE

### Structure

```
RootNavigator
├── AuthNavigator (when no JWT stored)
│   ├── SplashScreen          (no header)
│   ├── RoleSelectionScreen   (no header)
│   ├── PhoneInputScreen      (back arrow header)
│   └── OTPVerifyScreen       (back arrow header)
│
└── AppNavigator (when JWT exists)
    ├── TravelerNavigator (when role = TRAVELER)
    │   └── BottomTabNavigator
    │       ├── Tab: Home          → TravelerHomeScreen
    │       ├── Tab: Passport      → HealthPassportScreen
    │       ├── Tab: Journey       → JourneyTimelineScreen
    │       ├── Tab: Wearable      → WearableSyncScreen
    │       └── Tab: Alerts        → NotificationsScreen
    │   (Stack screens on top of tabs — not in tab bar)
    │       ├── HealthSelfieScreen (opened from Home tab)
    │
    └── AgentNavigator (when role = AGENT)
        └── BottomTabNavigator
            ├── Tab: Dashboard     → AgentDashboardScreen
            ├── Tab: Scan          → QRScannerScreen
            └── Tab: Cases         → CaseEscalationScreen
        (Stack screens on top of tabs)
            ├── HealthEntryFormScreen (opened from QR scan result)
            └── RiskDisplayScreen     (opened after form submit)
```

### Bottom Tab Bar Design (Both Roles)

- Background: #02172B (Navy Dark)
- Top border: 1px #1A3D5C
- Height: 64px (plus safe area)
- Active tab: Sky Blue icon + Sky Blue label
- Inactive tab: #5A7A9A icon + #5A7A9A label
- No background highlight on active — only icon/text color changes
- Icons: MaterialCommunityIcons
  - Home: `home-outline` / `home`
  - Passport: `card-account-details-outline` / `card-account-details`
  - Journey: `map-marker-path`
  - Wearable: `watch-variant`
  - Alerts: `bell-outline` / `bell-badge`
  - Dashboard: `view-dashboard-outline` / `view-dashboard`
  - Scan: `qrcode-scan`
  - Cases: `folder-alert-outline` / `folder-alert`

---

## SECTION 4 — API CLIENT SETUP

### `api/client.ts`

Configure Axios with:
- `baseURL`: from environment config (e.g., `http://localhost:8000/api/v1`)
- Request interceptor: attach JWT Bearer token from AsyncStorage on every request
- Response interceptor:
  - 401 response → clear stored JWT → navigate to AuthNavigator
  - 500 response → show global error toast
- Timeout: 15 seconds
- Headers: `Content-Type: application/json`, `Accept: application/json`

### API Module Contracts

Each API file exports async functions. All return typed responses.

#### `api/auth.api.ts`
```
register(phone, fullName, role, ...optionalFields)  → POST /auth/register
sendOTP(phone)                                       → POST /auth/otp/send
verifyOTP(phone, otp)                               → POST /auth/otp/verify → TokenResponse
refreshToken(refreshToken)                           → POST /auth/refresh
getProfile()                                         → GET  /auth/me
```

#### `api/checkpoint.api.ts`
```
submitCheckpoint(data)       → POST /checkpoint/submit → CheckpointResponse
getJourney(travelerId)       → GET  /checkpoint/journey/{traveler_id}
getHistoryByPNR(pnr)         → GET  /checkpoint/history/{pnr}
```

#### `api/wearable.api.ts`
```
getLiveReading(travelerId, profile)    → GET  /wearable/live/{traveler_id}
syncWearableData(travelerId, profile)  → POST /wearable/sync/{traveler_id}
getWearableHistory(travelerId)         → GET  /wearable/history/{traveler_id}
```

#### `api/admin.api.ts`
```
getDashboardStats()          → GET /admin/dashboard
listCases(status, limit)     → GET /admin/cases
updateCaseStatus(caseId, status, notes) → PUT /admin/case/{case_id}/status
```

#### `api/steg.api.ts` (IMPORTANT - connects to Task 2 steganography module)
```typescript
// These endpoints are INTERNAL ONLY and require X-Internal-Token header
// NEVER expose these to public internet - only for agent-to-backend communication

embedHealthData(file: File, payload: EmbedPayload)  
  → POST /api/v1/internal/steg/embed
  → Uploads photo, embeds encrypted health data
  → Returns: { photo_path, photo_hash, success }

extractHealthData(travelerId: string, checkpointNumber: number)
  → POST /api/v1/internal/steg/extract  
  → Extracts and decrypts health data from photo
  → Returns: { payload, integrity_verified, success }

verifyPhotoIntegrity(travelerId: string, checkpointNumber: number)
  → GET /api/v1/internal/steg/integrity/{traveler_id}/{checkpoint_number}
  → Verifies photo hasn't been tampered with
  → Returns: { integrity_verified, hash_match }
```

**CRITICAL SECURITY NOTE:**
- All `/internal/steg/*` endpoints require `X-Internal-Token` header
- Token must be stored in secure environment variable (NOT hardcoded)
- These endpoints should NEVER be called from public-facing screens
- Only Agent role can trigger steg operations
- Traveler role can VIEW steg photos but cannot trigger embed/extract

---

## SECTION 5 — ONBOARDING SCREENS

### Screen 24a — SplashScreen

**Purpose:** App launch. Establish brand. Transition to role selection.
**Duration:** 2.5 seconds auto-advance. No user interaction needed.

**Visual Layout (top to bottom, vertically centered):**
- Full screen background: Linear gradient from #02172B (top) to #04325A (bottom)
- Center: App logo mark — a shield icon with a pulse/heartbeat line through it (using MaterialCommunityIcons `shield-pulse-outline`, large size ~80px, color Sky Blue #86B5FA)
- Below icon: App name "AeroHealth Sentinel" in Display L, White, Inter Bold
- Below name: Tagline "Protecting borders with data" in Body M, muted text, Inter Regular
- Very bottom: Small text "v1.0 — Powered by AI" in Body S, muted
- Bottom safe area: Subtle animated progress bar (Sky Blue, width animates 0% → 100% in 2.5s)

**Behavior:**
- On mount: fade in logo + name with 400ms ease-in animation
- After 2.5s: check AsyncStorage for JWT token
  - Token exists + valid → navigate to AppNavigator (skip role selection)
  - No token → navigate to RoleSelectionScreen

**No API calls on this screen.**

---

### Screen 24b — RoleSelectionScreen

**Purpose:** User chooses whether they are a Traveler or Health Agent.
**Header:** None. Full screen experience.

**Visual Layout:**
- Background: #071A2B (App Background)
- Top section (40% of screen):
  - Centered illustration concept: Two overlapping circles — one with airplane icon, one with medical cross icon (both using vector icons, Sky Blue color, 40px each)
  - Below: "Who are you?" in Display L, White
  - Below: "Select your role to continue" in Body M, muted
- Middle section (40% of screen): Two role cards side by side
  - **Traveler Card:**
    - AppCard with subtle left accent in Sky Blue
    - Icon: `airplane-takeoff` (MaterialCommunityIcons), 32px, Sky Blue
    - Title: "Traveler" in Display M, White
    - Subtitle: "Monitor your health across checkpoints" in Body S, secondary text
    - When selected: Card border becomes Sky Blue (1.5px), subtle scale 1.02 animation
  - **Health Agent Card:**
    - Same structure
    - Icon: `stethoscope` (MaterialCommunityIcons), 32px, Sky Blue
    - Title: "Health Agent" in Display M, White
    - Subtitle: "Screen travelers at your checkpoint" in Body S, secondary text
- Bottom section (20%):
  - Primary AppButton: "Continue" — disabled until a role is selected
  - When role selected: button becomes active with haptic feedback (light impact)

**Behavior:**
- Tapping a card: deselects the other card, selects this one, light haptic
- Continue button: navigate to PhoneInputScreen, pass selected role as param

---

## SECTION 6 — AUTH SCREENS

### Screen 27a — PhoneInputScreen

**Purpose:** Enter phone number to receive OTP.
**Header:** Back arrow (goes to RoleSelectionScreen), no title, transparent background

**Visual Layout:**
- Background: #071A2B
- Top (30%): Role confirmation chip at top — small pill badge showing selected role ("Traveler" or "Health Agent") in Sky Blue text on #04325A background
- Main content (50%):
  - Title: "Enter your phone number" in Display L, White
  - Subtitle: "We'll send you a one-time verification code" in Body M, secondary
  - Phone input field:
    - Country code prefix button on left (+91 or selected country) — tapping opens country picker modal
    - AppInput for number (numeric keyboard)
    - Placeholder: "98765 43210"
  - For Traveler only — optional fields below a "Travel Details (Optional)" collapsible section:
    - PNR input (with MonoM font for the value)
    - Passport number input
    - These fields sync to registration but are not required for OTP
- Bottom (20%):
  - Primary button: "Send OTP"
  - Below button: "By continuing you agree to our Terms and Privacy Policy" in Body S, muted — "Terms" and "Privacy Policy" in Sky Blue underlined

**Behavior:**
- Send OTP tap:
  1. Validate phone (E.164 format)
  2. Show loading on button
  3. Call `register()` API (creates account if new)
  4. Call `sendOTP()` API
  5. Success → navigate to OTPVerifyScreen, pass phone + role
  6. Error → show inline error below input in Coral Red text

---

### Screen 27b — OTPVerifyScreen

**Purpose:** Enter 6-digit OTP, receive JWT, enter app.
**Header:** Back arrow, no title

**Visual Layout:**
- Background: #071A2B
- Top section:
  - Icon: `message-text-outline` in Sky Blue, 48px
  - Title: "Verify your number" in Display L, White
  - Subtitle: "Enter the 6-digit code sent to +91 XXXXX XXXXX" in Body M, secondary (show masked number)
- Middle section: 6 individual digit boxes in a row
  - Each box: 52px × 60px
  - Background: Surface (#0D2640)
  - Border: 1.5px #1A3D5C, increases to Sky Blue when focused
  - Font: Display M, White, centered, Inter Bold
  - Auto-advance to next box on digit entry
  - Auto-submit when 6th digit entered
  - Shake animation on wrong OTP
- Below boxes:
  - "Didn't receive the code?" in Body S, muted
  - Resend button: Sky Blue text, disabled for 30 seconds with countdown "Resend in 0:28"
- Bottom:
  - Primary button: "Verify" — disabled until all 6 digits filled

**Behavior:**
- Auto-submit on 6th digit
- On success:
  1. Store access_token and refresh_token in AsyncStorage
  2. Store user profile (id, role, name) in Redux
  3. Navigate to AppNavigator (RootNavigator handles role-based routing)
- On error:
  1. Clear all 6 boxes
  2. Shake animation on the box row
  3. Coral Red error text below: "Invalid code. X attempts remaining."

---

## SECTION 7 — TRAVELER SCREENS

### Screen 28 — TravelerHomeScreen

**Purpose:** Traveler's main dashboard. Shows current health status, journey stage, quick actions.
**Tab:** Home
**Header:** App logo (small, 24px) on left. "Good morning, James" on right (personalized greeting). No back button.

**Visual Layout (scrollable):**

**Block 1 — Journey Status Hero Card (full width, prominent)**
- Background: Linear gradient from #04325A to #02172B
- Large checkpoint progress indicator:
  - Three circles connected by lines: CP1 (NBO) — CP2 (DXB) — CP3 (BLR)
  - Completed checkpoints: filled Sky Blue circle with checkmark icon
  - Current checkpoint: animated pulsing Sky Blue ring
  - Future checkpoints: empty circle with dashed border, muted color
  - Between circles: horizontal line — completed segment is Sky Blue, future is muted
  - Below each circle: airport IATA code (Mono S) + city name (Body S, muted)
- Below progress: "Currently at: Checkpoint 1 of 3 — Nairobi" in Body M, secondary
- Below that: Current risk badge (RiskBadge component)

**Block 2 — Current Vitals Row (2×2 grid of VitalCards)**
- Temperature VitalCard (icon: `thermometer`, color: Temp Color)
- Heart Rate VitalCard (icon: `heart-pulse`, color: HR Color)
- Respiration Rate VitalCard (icon: `lungs`, color: RR Color)
- SpO2 VitalCard (icon: `water-percent`, color: SPO2 Color)
- All values are from most recent wearable sync or last checkpoint
- If no data yet: show dashes (—) and a subtle "Sync wearable to see live data" caption

**Block 3 — Quick Actions Row (horizontal scroll)**
- Action pill buttons (not full-width, inline):
  - "📷 Take Health Selfie" → navigates to HealthSelfieScreen
  - "📋 View Passport" → navigates to HealthPassportScreen
  - "⌚ Sync Wearable" → navigates to WearableSyncScreen
- Pills: #04325A background, Sky Blue text, 8px border radius, 12px 20px padding

**Block 4 — Last Checkpoint Summary Card (AppCard)**
- Title: "Last Screening" in Display M, White
- Airport + time: "Nairobi (NBO) · 3 hours ago" in Body S, secondary
- Vitals snapshot: Temperature and HR inline in one row
- Bottom of card: RiskBadge + clinical headline text (truncated to 2 lines)

**Block 5 — Pending Alerts (only shown if unresolved alerts exist)**
- Section header: "⚠ Active Alerts" — uses Coral Red ONLY if RED level, else Amber color
- Alert cards: one per alert, showing message + timestamp + alert level badge
- If no alerts: this block is hidden entirely

**APIs called on mount:**
- `GET /auth/me` → load profile
- `GET /checkpoint/journey/{traveler_id}` → load journey data
- `GET /wearable/live/{traveler_id}` → load latest vitals (poll every 30 seconds)

---

### Screen 29 — HealthSelfieScreen

**Purpose:** Traveler takes selfie. Photo is sent to backend to trigger steg embedding.
**Opened from:** Home screen quick action. Not a tab.
**Header:** "Health Check-in" title, close button (X) on right

**Visual Layout (full screen camera):**

**Camera View (full screen background):**
- Front-facing camera (selfie mode)
- Semi-transparent overlay frame: oval face guide in center (dashed Sky Blue line, 280px wide)
- Top overlay strip (semi-transparent dark navy): "Position your face in the oval" instruction
- Status bar: shows current time + battery

**Bottom Panel (slides up from bottom, semi-transparent dark navy, 280px height):**
- Before capture:
  - Instructions row: three small icon+text items in a row
    - `face-recognition` icon: "Face clearly visible"
    - `lightbulb-outline` icon: "Good lighting"
    - `emoticon-outline` icon: "Neutral expression"
  - Large circular capture button (80px diameter):
    - Outer ring: Sky Blue (#86B5FA), 3px stroke
    - Inner fill: White
    - Center icon: camera icon, Navy Dark
    - Tap: captures photo + haptic heavy impact
  - Below capture button: "Cancel" ghost button

- After capture (photo preview state):
  - Photo thumbnail (80px × 80px, border radius 8px) on left
  - Status text: "Photo ready. Submitting to health system..." in Body M, secondary
  - Animated progress spinner (Sky Blue)
  - Background: Upload in progress
  - Cancel button disabled during upload

- On success:
  - Replace panel with success state:
  - Large checkmark icon (Sky Blue, 64px) with fade-in animation
  - "Health check-in complete" in Display M, White
  - Risk level from backend response — RiskBadge component, large
  - Clinical headline text below
  - "Done" button → navigates back to Home

- On error:
  - Panel shows error state:
  - Warning icon (Coral Red, 48px)
  - Error message in Body M, Coral Red
  - "Try Again" primary button + "Cancel" ghost button

**Behavior on capture:**
1. Capture photo from camera (PNG preferred, convert if needed)
2. Display preview state
3. Call `POST /checkpoint/submit` with photo + current vitals (simulated) + form data
   (Note: Backend steg trigger happens server-side from this call)
4. Show loading
5. Receive CheckpointResponse
6. Show success or error state

---

### Screen 30 — HealthPassportScreen

**Purpose:** Shows the traveler's encrypted photo + full decoded health summary.
**Tab:** Passport

**Visual Layout (scrollable):**

**Block 1 — Passport Header (AppCard, full width)**
- Left side: Traveler's steg photo (thumbnail, 80px × 80px, rounded corners 8px, subtle glow/border in current risk color)
- Right side (stacked):
  - Name: Display M, White
  - PNR: Mono M, Sky Blue (e.g. "PNR: AI302")
  - Passport No: Mono S, muted
  - Current risk badge: RiskBadge component
- Below the photo+name row: small locked padlock icon + "End-to-end encrypted" in Body S, muted, with Sky Blue color padlock — communicates security to traveler

**Block 2 — Latest Health Summary (AppCard)**
- Title: "Health Summary" in Display M
- Clinical headline in Body L, colored by risk (Green/Amber/Red)
- Full clinical summary text in Body M, secondary (LLM generated)
- Recommended action in Body M, White, bold
- Timestamp: "Last updated at NBO checkpoint, 3 hours ago" in Body S, muted

**Block 3 — Active ICD-10 Codes (AppCard)**
- Title: "Medical Codes" in Display M
- Each code as a horizontal row:
  - Code in Mono M, Sky Blue (e.g. "A98.4")
  - Description in Body S, White (e.g. "Suspected Ebola virus disease")
  - Severity dot (colored circle, small): green for low severity, amber for medium, red for high
- If no codes: "No active medical codes." in Body M, muted

**Block 4 — Vitals at Last Checkpoint (AppCard)**
- 2×2 grid of VitalCards (same as Home dashboard)
- Subtitle below: "Recorded at [Airport] · [Time]" in Body S, muted

**Block 5 — Steg Security Info (AppCard, subtle)**
- Icon: `shield-check-outline`, Sky Blue
- Title: "Your data is protected" in Body M, White
- Body text explaining in simple terms what steganography means for them:
  "Your health data is hidden and encrypted inside your photo. Only health authorities at authorized checkpoints can access it." in Body S, secondary
- No technical jargon, no mention of ICD-10 or steganography by name

**APIs called:**
- `GET /checkpoint/journey/{traveler_id}` → for latest record
- `GET /auth/me` → for passport photo path

---

### Screen 31 — JourneyTimelineScreen

**Purpose:** Visual timeline of all 3 checkpoints + health trend chart.
**Tab:** Journey

**Visual Layout (scrollable):**

**Block 1 — Trend Chart (large, full width)**
- Title: "Health Trend" in Display M, White
- Line chart showing temperature and heart rate across checkpoints
- X-axis: Checkpoint labels (NBO, DXB, BLR) — even if not yet reached
- Y-axis: Left side = Temperature (°C), Right side = Heart Rate (bpm)
- Two lines:
  - Temperature line: Temp Color (#FF7043), circles at data points
  - Heart Rate line: HR Color (#E91E8C), circles at data points
- Future checkpoints (not yet screened): dashed line with empty circle
- Chart background: Surface (#0D2640)
- Chart padding: 16px all sides
- If only 1 checkpoint: single data point shown, message: "More data available after your next screening"

**Block 2 — Checkpoint Timeline (vertical list)**
Each checkpoint is a card with a left vertical line connecting them:

- **Checkpoint 1 (Completed)**
  - Status: Large filled circle (Sky Blue for cleared, Coral Red for flagged)
  - Left side: Vertical connecting line (Sky Blue, 2px)
  - Content:
    - Airport: "Nairobi (NBO)" in Display M, White
    - Country: "Kenya" in Body S, muted
    - Timestamp: "June 14, 2025 · 09:32 AM" in Body S, muted
    - Risk badge: RiskBadge
    - Vitals snapshot: two inline pills: "38.7°C · 102bpm"
    - Clinical headline: 2-line truncated text in Body M, secondary
    - Expandable section (tap to expand): full vitals + ICD-10 codes + agent notes

- **Checkpoint 2 (Completed or Pending)**
  - Same structure as above if completed
  - If pending: dashed border card, icon `clock-outline`, text "Not yet screened"

- **Checkpoint 3 (Always shows as future on this screen)**
  - Same pending treatment as above

**Block 3 — Journey Summary (AppCard, bottom)**
- Title: "Journey Summary" in Display M
- Rows:
  - Checkpoints completed: "2 of 3"
  - Overall trajectory: "DETERIORATING / STABLE / IMPROVING" with color and icon
  - Temperature trend: "+1.6°C since origin" in Coral Red if rising, Green if stable
  - Critical flags raised: List of flag names if any, muted if none

**APIs called:**
- `GET /checkpoint/journey/{traveler_id}` → full journey + all checkpoints

---

### Screen 32 — WearableSyncScreen

**Purpose:** Show live simulated wearable data. Visual representation of real-time health.
**Tab:** Wearable

**Visual Layout:**

**Block 1 — Device Status Card (AppCard)**
- Left: Wearable icon `watch-variant`, 40px, Sky Blue
- Right:
  - Device name: "AeroHealth Wearable" in Body M, White
  - Status pill: "CONNECTED" in Sky Blue on #04325A, or "DISCONNECTED" in muted
  - Device ID: "SIM-TRV8821" in Mono S, muted
- Sync button on the right: `refresh` icon, Sky Blue, taps triggers sync API

**Block 2 — Live Vitals (large display)**
- 2×2 grid — same VitalCards as Home but LARGER
- Each card: 48% width, taller (more breathing room)
- Add: small "LIVE" badge in top right of each card (pulsing green dot + "LIVE" text in Body S, #00C896)
- Values update every 30 seconds (polling)
- When value changes: brief scale animation on the number (0.95 → 1.0, 200ms)

**Block 3 — 5-Minute History Mini Chart**
- Small area chart for each vital (4 small charts, 2×2 grid)
- Shows last 10 readings
- Each chart: 100px height, full card width
- Sky Blue fill with 20% opacity, Sky Blue stroke
- No axis labels — just trend shape
- Title above each: "Temperature Last 10 mins", etc.

**Block 4 — Activity Level (AppCard)**
- Large icon: `walk` or `seat-outline` based on activity_level value
- Activity label: "RESTING" in Display M, color based on level
- Steps today: "24 steps" in Body M, muted

**Behavior:**
- On mount: call `GET /wearable/live/{traveler_id}` 
- Poll every 30 seconds: same endpoint
- "Sync Now" button: call `POST /wearable/sync/{traveler_id}` → shows loading → refreshes all cards
- Show last synced timestamp below device card: "Last synced 28 seconds ago"

---

### Screen 33 — NotificationsScreen

**Purpose:** All alerts and push notifications for the traveler.
**Tab:** Alerts (badge shows unread count)

**Visual Layout:**

**Header:**
- Title: "Alerts & Updates" in Display L, White
- Right: "Mark all read" ghost button in Sky Blue

**Empty state (if no alerts):**
- Center screen: `bell-sleep-outline` icon, 64px, muted color
- "No alerts yet" in Display M, muted
- "You'll be notified of any health risk updates here." in Body M, muted

**Notification list (if alerts exist):**
Each notification is a row card:

- Unread notifications: left border 3px in alert level color, slightly brighter background (#132E4A)
- Read notifications: no left border, standard Surface background

Each row contains:
- Left: Alert level icon
  - CRITICAL/RED: `alert-circle` in Coral Red (#F8635B) — 24px
  - HIGH/AMBER: `alert` in Amber (#F5A623) — 24px
  - INFO/GREEN: `information` in Sky Blue — 24px
- Center:
  - Alert title in Body L, White, bold if unread
  - Alert message in Body M, secondary (2-line truncated)
  - Timestamp in Body S, muted (relative: "3 hours ago")
- Right: Unread blue dot (8px, Sky Blue) if unread, nothing if read

**Grouping:**
- "Today" section header
- "Earlier" section header
- Section headers: Body S, muted, uppercase, letter-spacing 0.5px

**Behavior:**
- Tap notification: mark as read, expand details in a modal (full message + recommended action)
- Pull to refresh: reload alerts
- Notifications arrive via Firebase FCM push in background

---

## SECTION 8 — AGENT SCREENS

### Screen 34 — AgentDashboardScreen

**Purpose:** Agent's command center. Shows today's stats + recent screening queue.
**Tab:** Dashboard
**Header:** Agent name on left, airport badge on right (e.g. "BLR" pill in Sky Blue)

**Visual Layout (scrollable):**

**Block 1 — Shift Summary Row (3 stat cards, horizontal)**
Three small stat cards in a row:
- Card 1: "Screened Today" — large number in Display XL, Sky Blue
- Card 2: "Flagged" — large number in Display XL, Amber or muted if 0
- Card 3: "Quarantined" — large number in Display XL, Coral Red ONLY if > 0, else muted

Each card: AppCard with no accent bar, center-aligned content, compact padding (12px)

**Block 2 — Pending Alerts Banner (only shows if there are pre-alerts from other checkpoints)**
- Full width card, accent left bar in Coral Red (RED) or Amber
- Icon: `alert-circle` in appropriate color
- Title: "Incoming High-Risk Traveler" in Display M, appropriate color
- Body: "Traveler [Name] (PNR: AI302) flagged at Dubai. Risk: RED. Arriving in ~45 minutes." in Body M, White
- Button: "View Details" — opens modal with full alert info

**Block 3 — Recent Screenings (vertical list)**
- Section header: "Recent Screenings" with "See All" link on right
- Each item is a compact row:
  - Left: Traveler initials avatar (40px circle, #04325A background, White initials, Body M Bold)
  - Center:
    - Traveler name in Body L, White
    - PNR + airport in Mono S, muted
    - Screened time in Body S, muted
  - Right: RiskBadge (compact size)

**Block 4 — Scan New Traveler CTA (bottom, always visible above tab bar)**
- Full-width primary AppButton: "📷 Scan Traveler QR Code"
- Navigates to QRScannerScreen
- This is the most important action — position it prominently

**APIs called on mount:**
- `GET /admin/dashboard` → daily stats
- `GET /admin/cases?status=OPEN&limit=10` → recent cases for queue

---

### Screen 35 — QRScannerScreen

**Purpose:** Agent scans the traveler's QR code to begin a checkpoint session.
**Tab:** Scan
**Header:** "Scan Traveler" title, close button

**Visual Layout (full screen camera):**

**Camera View (full screen):**
- Rear camera
- Scanning overlay:
  - Semi-transparent dark overlay on entire screen
  - Center: transparent square cutout (240px × 240px) — the scan area
  - Four corner brackets in Sky Blue (not a full border — just the 4 corners, L-shaped, 24px length)
  - Animated scanning line: Sky Blue horizontal line sweeps up and down inside the square (1.5s loop)
- Top panel (semi-transparent dark):
  - "Point camera at traveler's QR code" in Body M, White, centered
- Bottom panel (semi-transparent dark, 160px):
  - Current airport label: "Checkpoint: Bangalore (BLR)" in Body M, secondary
  - "Having trouble? Enter manually" ghost button → opens manual entry modal (text input for traveler ID)

**On QR scan success:**
- Scanning animation stops
- Green checkmark appears over the square (animated scale-in)
- Haptic heavy impact
- Show traveler info quick preview at bottom:
  - AppCard slides up (200ms) with:
    - Traveler name + PNR
    - Previous checkpoint history (compact: "Screened at NBO ✓ DXB ✓")
    - Pre-alert indicator if this traveler has a pending alert from previous checkpoint
    - RiskBadge showing last known risk level
    - Primary button: "Begin Screening" → navigates to HealthEntryFormScreen
    - Ghost button: "Not this traveler? Scan again"

**On scan error or invalid QR:**
- Red flash (screen briefly tints to Coral Red, 200ms)
- Error text below scan area: "Invalid QR code. Please try again." in Coral Red
- Continue scanning

**APIs called on QR read:**
- `GET /checkpoint/journey/{traveler_id}` (decoded from QR) → pre-fetch traveler history

---

### Screen 36 — HealthEntryFormScreen

**Purpose:** Agent fills in all health screening data for the traveler.
**Opened from:** QR scanner success. NOT a tab.
**Header:** "Health Screening — [Traveler Name]" title, back button

**Visual Layout (scrollable form):**

**Top Info Bar (sticky, not scrollable):**
- Traveler name + PNR in one row
- Last risk badge from previous checkpoint
- "Checkpoint [N] of 3 — [Airport]" label

**Section 1 — Vital Signs**
Section header: "Vital Signs" in Body S uppercase muted

- Temperature field:
  - AppInput with `thermometer` icon prefix
  - Numeric keyboard with decimal
  - Unit label suffix: "°C"
  - Below field: color-coded interpretation — appears as you type:
    - < 37.5°C: "Normal" in Green
    - 37.5–38.4°C: "Low-grade fever" in Amber
    - ≥ 38.5°C: "High fever — Ebola risk" in Coral Red
    - This real-time feedback is important for agents to see immediately

- Heart Rate field:
  - AppInput with `heart-pulse` icon prefix, numeric, unit "bpm"
  - Interpretation: < 60 "Low", 60-100 "Normal", > 100 "Elevated" (Amber), > 120 "High" (Coral Red)

- Respiration Rate field:
  - AppInput with `lungs` icon prefix, numeric, unit "breaths/min"
  - Optional field

- Weight field:
  - AppInput with `scale` icon prefix, numeric, unit "kg"
  - Optional field

**Section 2 — Symptom Checklist**
Section header: "Symptoms" in Body S uppercase muted

Six SymptomToggle components (toggle button style, not checkboxes):
- Fever
- Fatigue
- Muscle pain (Myalgia)
- Vomiting
- Bleeding (⚠ if toggled ON, shows small Coral Red warning: "Critical symptom — verify immediately")
- Rash

SymptomToggle design:
- Default: #04325A background, muted text, symptom name
- Selected: Sky Blue background, Navy text (not red — red is only for the final risk verdict)
- Exception: Bleeding toggle selected state: Coral Red background, White text, with `alert` icon prefix
- Arranged as a 2-column grid of toggle buttons, 48px height each

**Section 3 — Test Results**
Section header: "Test Results" in Body S uppercase muted

- Swab Result selector — three option buttons in a row:
  - "NEG" — when selected: Green (#00C896) background, White text
  - "PENDING" — when selected: Amber (#F5A623) background, White text
  - "POS" — when selected: Coral Red (#F8635B) background, White text, `alert` icon prefix + haptic heavy impact on tap
  - On POS selection: modal appears: "Confirm Positive Swab — This will immediately flag this traveler as RED and notify health authorities. Are you sure?" with Confirm (danger button) and Cancel

**Section 4 — Agent Notes**
- Large multiline AppInput (4 lines minimum)
- Placeholder: "Additional observations..."
- Optional field

**Bottom (sticky, not scrollable):**
- AppButton primary: "Submit Screening"
- Disabled until Temperature and Heart Rate fields are filled
- On tap: validate all fields → show confirmation modal → on confirm: call API → navigate to RiskDisplayScreen

**Confirmation modal before submit:**
- Title: "Confirm Health Screening"
- Summary: temperature, HR, symptoms count, swab result in a quick list
- "Submit" danger button (because this is a permanent health record)
- "Review" ghost button to go back

**APIs called on submit:**
- `POST /checkpoint/submit` with all form data + traveler_id + checkpoint_number

---

### Screen 37 — RiskDisplayScreen

**Purpose:** Show the ML risk assessment result to the agent. This is the most critical screen in the app.
**Opened from:** HealthEntryFormScreen after successful submit.
**Header:** "Assessment Result" title, no back button (prevent re-submission)

**Visual Layout (NOT scrollable — everything fits on one screen):**

**Top 40% — Risk Score Display (the dramatic reveal)**
- Full-width card with background color matching risk level:
  - GREEN: #003D2E background with subtle green radial glow
  - AMBER: #3D2800 background with subtle amber radial glow
  - RED: #3D0A07 background with subtle pulsing red glow (animated, 2s loop)

- Center of card:
  - Large circular gauge (120px diameter):
    - Outer ring: colored by risk level (thick, 8px stroke)
    - Inner fill: slightly lighter version of card background
    - Center number: risk score (e.g. "82") in Display XL (48px), Bold, risk color
    - Below number: "RISK SCORE" in Body S, muted, uppercase
  - Below gauge: RiskBadge (large version, 18px font)
  - Below badge: Status label "QUARANTINE REQUIRED" / "ENHANCED MONITORING" / "CLEARED TO PROCEED"

**Middle 35% — Risk Factors (why this score)**
- Title: "Key Risk Factors" in Display M, White
- List of top 3 SHAP factors from ML response:
  Each factor is a row:
  - Factor name (formatted nicely: "temp_delta_total" → "Temperature Rise"): Body M, White
  - Impact bar: thin horizontal bar (8px height, full width), filled proportionally to impact value, colored by risk level
  - Impact label: "HIGH / MED / LOW" pill badge on right

**Bottom 25% — Action Protocol**
This section changes completely based on risk level:

**GREEN protocol:**
- Icon: `check-circle` in #00C896, 32px
- Text: "This traveler is cleared for entry" in Body L, #00C896
- Primary button: "Issue Health Clearance" in Green (custom — not Sky Blue, not Red)
- This button marks case as CLEARED in backend

**AMBER protocol:**
- Icon: `alert` in Amber (#F5A623), 32px
- Text: "Enhanced monitoring required" in Body L, Amber
- Instructions text (2 lines): "Direct traveler to secondary screening area. Issue wearable device if available." in Body M, secondary
- Primary button: "Flag for Monitoring" in Amber color — Sky Blue is NOT used here
- Secondary ghost: "Override to CLEARED" (requires confirmation modal)

**RED protocol (most critical — full danger design):**
- Background of entire bottom section: subtle #3D0A07 (dark red)
- Icon: `alert-circle` in Coral Red (#F8635B), 40px, pulsing animation
- Text: "IMMEDIATE ISOLATION REQUIRED" in Display M, Coral Red, uppercase bold
- Instructions: "Move traveler to isolation room. Do not allow further transit. Contact health authority." in Body M, White
- Two buttons:
  - "Initiate Quarantine Protocol" — danger AppButton (full Coral Red) → opens CaseEscalationScreen
  - "Override — I disagree" ghost button → opens override confirmation modal with warning text

**Override confirmation modal:**
- Title: "Override Risk Assessment"
- Body: "You are about to override a RED risk assessment. This action is logged and will be reviewed. Provide a reason:"
- Text input for reason (required)
- Buttons: "Override to AMBER" or "Override to GREEN" (both require reason)
- All overrides are logged to audit trail in backend

**APIs called:**
- Result comes from navigation params (already fetched in previous screen)
- "Issue Health Clearance" → `PUT /admin/case/{id}/status`

---

### Screen 38 — CaseEscalationScreen

**Purpose:** Manage RED cases. Initiate quarantine. Escalate to health authority.
**Tab:** Cases (for agents) OR opened directly from RiskDisplayScreen

**Visual Layout (scrollable):**

**Block 1 — Case Header (AppCard, danger styling)**
- Left accent bar: Coral Red (4px)
- Case number: "AHS-2025-00001" in Mono M, Sky Blue
- Status badge: CaseStatus pill (OPEN / INVESTIGATING / ESCALATED / RESOLVED)
- Traveler name + PNR in Display M, White
- Risk level badge (large RiskBadge)
- Opened: timestamp in Body S, muted

**Block 2 — Escalation Actions (AppCard)**
- Title: "Required Actions" in Display M, White
- Checklist of protocol steps (each is a tappable row that can be checked off):
  - ☐ "Move traveler to isolation room"
  - ☐ "Collect contact information of fellow passengers"
  - ☐ "Notify airport health authority"
  - ☐ "Arrange Ebola PCR test"
  - ☐ "Document case in health authority system"
  - Checked items get strikethrough + muted style + checkmark in Sky Blue
  - This checklist is local UI only — not tracked in backend per item

**Block 3 — Health Authority Notification (AppCard)**
- Title: "Escalate to Authority" in Display M
- Body: "Notify ICMR and Indian health authorities of this case." in Body M, secondary
- Large primary button: "Send Alert to ICMR" — calls backend escalation endpoint
  - After tap: shows loading → success state (card turns green-ish with "Authority Notified" + timestamp)
  - Once sent: button is disabled and replaced with success confirmation

**Block 4 — Full Health Timeline (collapsible)**
- "View Full Health Timeline" — tappable header row
- Expands to show all 3 checkpoint records (compact cards)
- Same structure as traveler's Journey Timeline

**Block 5 — Case Notes**
- Multiline AppInput for agent notes
- "Save Notes" button below

**Block 6 — Resolve Case (bottom, danger zone)**
- AppDivider with "Case Resolution" label
- Two buttons:
  - "Resolve Case" ghost button (closes case as resolved)
  - On tap: confirmation modal: "Confirm Resolution — Final diagnosis + Outcome text input required"
- Resolution is irreversible — warn clearly

**APIs called:**
- `GET /admin/cases` → case data
- `PUT /admin/case/{id}/status` → update case status
- `GET /checkpoint/journey/{traveler_id}` → full timeline

---

## SECTION 9 — GLOBAL UI PATTERNS

### Loading States
- Screen-level loading: full screen overlay with centered animated logo mark (shield icon) + "Loading..." in Body M, secondary
- Component-level loading: Skeleton loader (shimmer effect from left to right, using #0D2640 → #132E4A gradient)
- Button loading: ActivityIndicator replaces button text (same color)
- Inline loading: small Sky Blue spinner

### Error States
- API error → bottom sheet modal slides up:
  - Icon: `wifi-off` or `alert-circle`, Sky Blue or Coral Red depending on severity
  - Title: specific error message (not generic "Something went wrong")
  - Body: what the user should do
  - Buttons: "Try Again" primary + "Go Back" ghost

### Empty States
- Each empty state has a unique icon (never reuse the same icon across screens)
- Title: what is empty
- Subtitle: why and what to do
- CTA button where relevant

### Toast Notifications
- Slides in from top, auto-dismiss after 3 seconds
- Success: Sky Blue left border, dark surface background
- Warning: Amber left border
- Error: Coral Red left border — used sparingly, only for real errors

### Modals / Bottom Sheets
- Background: #02172B with 50% opacity overlay
- Bottom sheet: Surface Elevated (#132E4A) background, border radius top-left/right 24px
- Drag handle: small 40px × 4px bar, muted color, centered at top
- Max height: 85% of screen

### Haptic Feedback Rules
- Light impact: tab selection, toggle on
- Medium impact: button tap, card selection
- Heavy impact: capture photo, QR scan success, POS swab toggle
- Error pattern: [heavy, 50ms pause, heavy] — used on invalid OTP

### Pull to Refresh
- All list/data screens support pull-to-refresh
- Refresh indicator: Sky Blue color

---

## SECTION 10 — PERFORMANCE & SECURITY

### JWT Token Management
- Store access_token and refresh_token in AsyncStorage (encrypted)
- Axios interceptor reads token before each request
- On 401: automatically call refresh endpoint
- On refresh failure: clear tokens + redirect to login
- Never log tokens to console

### Image Security
- Steg photos received from backend are stored in app's private document directory
- Never expose steg photo path in navigation params (use health_record_id reference only)
- Clear steg photos from local storage when traveler journey is complete

### Offline Handling
- `NetInfo` library to detect connection state
- Offline banner: fixed top bar: "No internet connection — some features unavailable" in Amber
- Screens that require connectivity: disable interactive elements + show offline state

### Sensitive Data Display
- Never show full passport number on screen — always mask: "A****567"
- Never show PNR on traveler-facing screens in large text (only on Passport screen as secondary info)
- Clinical data: always confirm user is authenticated before rendering

---

## SECTION 11 — BACKEND INTEGRATION NOTES

### Connecting to Your Task 1 Backend

The frontend connects to the FastAPI backend you built in Task 1.

**Backend URL Configuration:**
```typescript
// mobile/src/api/client.ts
const API_BASE_URL = __DEV__ 
  ? 'http://localhost:8000/api/v1'       // Development (local backend)
  : 'https://api.aerohealth.com/api/v1'; // Production
```

**Environment Variables (mobile/.env):**
```bash
API_BASE_URL=http://localhost:8000/api/v1
STEG_INTERNAL_TOKEN=your-secret-token-from-backend-env
FIREBASE_PROJECT_ID=your-firebase-project
```

### Task 2 Steganography Integration

**Flow: Agent captures photo → Backend embeds health data → Photo stored**

1. **Agent uses HealthSelfieScreen** to capture traveler's photo
2. **Frontend calls** `POST /api/v1/internal/steg/embed` with:
   - Photo file (PNG, converted from camera)
   - Traveler ID + PNR
   - Checkpoint number
   - X-Internal-Token header
3. **Backend (Task 2 module):**
   - Encrypts health data with AES-256-GCM
   - Embeds encrypted data in photo LSB
   - Computes SHA-256 hash
   - Saves to `steg_photos/{traveler_id}/cp{checkpoint_number}.png`
   - Returns photo path + hash
4. **Frontend displays** success state with risk assessment

**Traveler viewing their Health Passport:**
- Frontend calls `GET /checkpoint/journey/{traveler_id}` to get latest health record
- Health record contains `photo_url` pointing to steg photo
- Photo is displayed on HealthPassportScreen
- Data is ALREADY decrypted by backend when journey endpoint is called
- Frontend never handles raw encrypted payloads

**Security Flow:**
```
Agent App → X-Internal-Token → Backend Steg Endpoints → ALLOWED
Traveler App → No Token → Backend Steg Endpoints → REJECTED (403 Forbidden)
Public Internet → No Token → /internal/* → BLOCKED at nginx/load balancer
```

### Testing the Full Stack

**1. Start Backend (from workspace root):**
```bash
cd Aviation
source venv/Scripts/activate  # Windows Git Bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

**2. Start Mobile App (from mobile/ directory):**
```bash
cd mobile
npm start

# In separate terminals:
npm run android  # Android emulator
npm run ios      # iOS simulator (Mac only)
```

**3. Test End-to-End Flow:**
- Register as Agent → Login
- Scan QR code (or enter traveler ID manually)
- Fill health form with fever + high temp (38.7°C)
- Submit → Backend runs ML risk scoring
- Backend calls steg embed (Task 2)
- Risk display screen shows RED/AMBER/GREEN
- Check `steg_photos/` directory for generated PNG

---

## SECTION 12 — CHECKLIST

Verify every item before marking Task 3 complete:

- [ ] Project initialized with TypeScript strict mode
- [ ] All packages installed and linked (especially camera + FCM)
- [ ] `theme/` folder with all 5 files — no hardcoded colors anywhere in screen files
- [ ] Navigation structure matches Section 3 exactly — RootNavigator switches on JWT presence
- [ ] RoleSelectionScreen → stores selected role → PhoneInputScreen uses it
- [ ] OTPVerifyScreen → on success: stores JWT + role → navigates based on role
- [ ] TravelerNavigator: 5 tabs with correct icons active/inactive states
- [ ] AgentNavigator: 3 tabs with correct icons
- [ ] Red (#F8635B) appears ONLY in: RiskBadge RED, danger buttons, Bleeding toggle selected, RED risk cards, error states, Coral Red alert icons — NOWHERE else
- [ ] VitalCard component reused across Home, Passport, Wearable screens
- [ ] RiskBadge component used consistently on all screens
- [ ] RiskDisplayScreen: full-screen layout without scrolling — everything fits
- [ ] RED protocol on RiskDisplayScreen has pulsing animation on the alert icon
- [ ] QR scanner has animated scanning line
- [ ] HealthEntryFormScreen: temperature interpretation appears in real-time as agent types
- [ ] POS swab tap triggers confirmation modal with haptic heavy impact
- [ ] All API calls are in `api/` folder — no fetch/axios calls inside screen components
- [ ] Redux store manages: auth state, journey data, wearable data
- [ ] AsyncStorage used for JWT persistence across app restarts
- [ ] All screens handle: loading state, error state, empty state
- [ ] Pull-to-refresh on: Home, Journey, Notifications, Agent Dashboard, Cases
- [ ] Offline banner implemented with NetInfo
