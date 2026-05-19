# MenuKart — Product Requirements Document (PRD)

**Project:** MenuKart (Project 12)
**Tagline:** Recipe-Based Grocery Bundles — Buy by Dish, Not by Ingredient
**Owner / Assigned Developers:** Developer 32 (Backend), Developer 33 (Frontend + Mobile)
**Document Version:** v1.0
**Date:** 2026-05-19

---

## 1. Product Overview

MenuKart is a recipe-driven grocery commerce platform. Instead of buying raw groceries by weight/quantity (1 kg rice, 200 g lentils, 100 g spices), the customer browses by **dish** (e.g. *"Biryani for 4 people"*) and receives a pre-measured bundle of every ingredient needed for that exact recipe — rice, chicken, spices, oil, ghee, and garnish — portioned and delivered together.

The platform also sells:
- **Health-condition meal kits** (diabetic, kidney, cancer, obesity, pregnancy)
- **Subscription meal plans** (weekly 7-day kits)
- **Community-built bundles** (home cooks publish their own recipe bundles)

MenuKart reduces household grocery waste, removes the 45 minutes/week spent on meal planning + shopping, and enables restaurant-quality home cooking without visiting multiple shops.

---

## 2. Goals & Objectives

| # | Goal | Target |
|---|------|--------|
| G1 | Reduce household grocery waste | 70% reduction vs. ingredient-based shopping |
| G2 | Save customer time on meal planning | 45 min/week saved per household |
| G3 | Make health-condition nutrition accessible | All packs dietician-certified |
| G4 | Enable home cooks to monetise expertise | Community bundle marketplace, 10% platform commission |
| G5 | Build India's largest recipe-precision library | 1,000+ recipes in Year 1 |

---

## 3. Target Users

| Persona | Profile | Primary Need |
|---------|---------|--------------|
| **Busy Home Cook** | Working professional, 25–45, urban | Save planning + shopping time |
| **Health-Condition Family** | Member with diabetes/kidney/pregnancy | Doctor-verified nutrition |
| **New Cook / Bachelor** | First-time cook, student, single | Exact ingredients + cooking guidance |
| **Home Chef / Community Creator** | Skilled home cook | Monetise recipes |
| **Subscription Family** | Dual-income household | Weekly auto-delivery, predictable meals |

---

## 4. Functional Requirements

### 4.1 Recipe & Bundle Management
- FR-1.1 System maintains a recipe library of **1,000+ Indian recipes**.
- FR-1.2 Each recipe stores a **base serving size** and scales ingredient quantities proportionally.
- FR-1.3 Customer selects serving size from presets: **2, 4, 6, 10** persons.
- FR-1.4 System auto-calculates all ingredient quantities based on serving size.
- FR-1.5 Each recipe bundle displays **calorie count per serving**.
- FR-1.6 Each bundle includes a **QR code → SkillsDrome cooking video** link.
- FR-1.7 Dietary filters: **Vegetarian, Vegan, Jain, Halal** — applied to every bundle and search.

### 4.2 Health-Condition Packs
- FR-2.1 Pre-curated packs for **Diabetes, Kidney, Cancer, Obesity, Pregnancy**.
- FR-2.2 Each pack must be approved by a **registered dietician** before being listed.
- FR-2.3 Pack contents reviewed + updated **quarterly**.
- FR-2.4 Dietician portal supports add / edit / certify workflows with audit trail.

### 4.3 User Accounts & Subscriptions
- FR-3.1 Registration via email or phone with **OTP verification**.
- FR-3.2 Profile stores dietary preferences + health conditions.
- FR-3.3 **Weekly subscription**: 7 meal kits delivered every Monday.
- FR-3.4 **Monthly subscription** with auto-renewal via **Razorpay**.
- FR-3.5 Users can pause / resume / cancel subscriptions at any time.

### 4.4 Community Bundle Builder
- FR-4.1 Verified home cooks can create + publish custom recipe bundles.
- FR-4.2 Creator sets price, ingredient list, and cooking instructions.
- FR-4.3 Platform takes **10% commission** on community bundle sales.
- FR-4.4 Bundles must pass a **quality check** before going public.

### 4.5 Ingredient Sourcing & Logistics
- FR-5.1 Every ingredient must be traceable to a **named local supplier**.
- FR-5.2 **Shiprocket API** handles delivery slot booking + tracking.
- FR-5.3 Real-time delivery status in user dashboard.
- FR-5.4 **Leftover meal plan**: system suggests next-day recipe using bundle leftovers.

### 4.6 Cross-Project Integration
- FR-6.1 Integrate with **EduCIBIL (Project 1)** — user credit/identity scoring for community cook onboarding.
- FR-6.2 Integrate with **SkillsDrome (Project 2)** — cooking videos linked from bundle QR codes.

---

## 5. Non-Functional Requirements

| Category | Requirement |
|----------|-------------|
| **Performance** | API p95 latency < 300 ms; recipe search < 500 ms |
| **Scalability** | Handle 50k concurrent users, 10k orders/day at launch |
| **Availability** | 99.5% uptime, GCP multi-zone deployment |
| **Security** | OWASP Top-10 hardening, JWT auth, encrypted PII, PCI-DSS via Razorpay |
| **Privacy** | Health-condition data treated as sensitive; consent required |
| **Localisation** | English + Hindi at launch; extensible to regional languages |
| **Mobile** | Flutter app, Android 8+ and iOS 14+ |
| **Accessibility** | WCAG 2.1 AA on web (Next.js) |

---

## 6. Success Metrics (KPIs)

- Recipe bundles ordered per day
- Active subscription meal plans
- Health pack orders per month
- Waste-reduction % (self-reported survey + portion data)
- Community bundle GMV
- Dietician approval turnaround time
- 30-day customer retention

---

## 7. Tech Stack (per project brief)

| Layer | Choice |
|-------|--------|
| Backend | **FastAPI** (Python) |
| Database | **PostgreSQL** |
| Web Frontend | **Next.js** |
| Mobile | **Flutter** |
| Recipe Engine | Custom ingredient calculator |
| Logistics | **Shiprocket API** |
| Payments | **Razorpay** |
| Dietician Verification | External Dietician API |
| Cloud | **GCP** (Cloud Run, Cloud SQL, Cloud Storage, Pub/Sub) |

---

## 8. Release Milestones (16 weeks)

| Phase | Weeks | Deliverable |
|-------|-------|-------------|
| **Phase 1** | 1–4 | Recipe library (1,000 recipes), ingredient calculator, bundle builder |
| **Phase 2** | 5–8 | Health condition packs, dietician verification, calorie counter |
| **Phase 3** | 9–12 | Subscription meal plans, local cook network, cooking video links |
| **Phase 4** | 13–16 | Mobile app, logistics, payments, community bundle creator, launch |

---

## 9. Out of Scope (v1)

- Restaurant takeaway / cloud kitchen integration
- Live chef video consults
- Bulk / B2B orders
- International cuisines (Italian, Continental, etc.) — Indian only at launch
- Same-day delivery (delivery slot is next-day onwards)

---

## 10. Risks & Mitigations

| Risk | Mitigation |
|------|------------|
| Ingredient supply variance (price/availability) | Multi-supplier per ingredient, daily price sync |
| Dietician approval bottleneck | Pool of 5+ certified dieticians, SLA-based queue |
| Recipe-portion accuracy complaints | User feedback loop + portion recalibration job |
| Shiprocket delivery delays | Allow user reschedule; fallback courier integration |
| Community bundle quality | Mandatory QC + 4-star min rating to stay listed |
