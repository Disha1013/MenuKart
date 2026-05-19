# MenuKart — Step-by-Step Implementation Guide

This guide walks both developers from an empty repository to a launched product across the 16-week schedule. Each step lists **owner**, **deliverable**, and **acceptance check**.

- **Dev 32** → Backend (FastAPI), DB, recipe engine, ingredient calculator, health-pack system, logistics
- **Dev 33** → Frontend (Next.js), Mobile (Flutter), subscription UX, community bundle builder, dietician portal

---

## PHASE 0 — Project Setup (Day 0–3)

| # | Step | Owner | Deliverable | Acceptance |
|---|------|-------|-------------|------------|
| 0.1 | Initialise mono-repo (`backend/`, `frontend/`, `mobile/`, `docs/`, `infra/`) | Dev 32 | Repo skeleton on GitHub | `git clone` works |
| 0.2 | Set up `backend/requirements.txt` + virtualenv | Dev 32 | `pip install -r requirements.txt` succeeds | `uvicorn app.main:app` returns 200 on `/health` |
| 0.3 | Provision GCP project: Cloud SQL (Postgres 15), Cloud Storage bucket, Cloud Run service, Secret Manager | Dev 32 | `terraform apply` clean | resources visible in console |
| 0.4 | Wire CI (GitHub Actions): lint + test on PR, deploy to Cloud Run on `main` | Dev 32 | green pipeline | preview URL on PR |
| 0.5 | Set up `frontend/` with `pnpm create next-app` (TypeScript, App Router, Tailwind) | Dev 33 | Next.js home page | `pnpm dev` shows hello |
| 0.6 | Set up `mobile/` with `flutter create menukart_app` | Dev 33 | Flutter starter app runs on emulator | screen renders |
| 0.7 | Shared `.env.example` documenting every secret | Both | committed | each var has comment |

---

## PHASE 1 — Recipe Library & Bundle Builder (Weeks 1–4)

### Backend (Dev 32)

| # | Step | Deliverable |
|---|------|-------------|
| 1.1 | Define SQLAlchemy models: `User`, `Ingredient`, `Recipe`, `RecipeIngredient`, `Bundle`, `BundleItem`, `Supplier`, `SupplierIngredient` | `app/models/` files |
| 1.2 | Alembic migration `0001_initial` | `alembic upgrade head` works |
| 1.3 | Pydantic schemas for create/read/update of each model | `app/schemas/` |
| 1.4 | CRUD endpoints `/api/v1/recipes`, `/api/v1/ingredients`, `/api/v1/suppliers` | OpenAPI docs at `/docs` |
| 1.5 | **Ingredient calculator** service: `calculate_bundle(recipe_id, servings) -> Bundle` — scales `quantity_per_base_serving × servings` and picks preferred supplier | unit tests pass |
| 1.6 | Endpoint `POST /api/v1/bundles/generate` taking `{recipe_id, servings}` and returning a Bundle | integration test |
| 1.7 | Seed script `scripts/seed_recipes.py` → import 1,000 recipes from a CSV (Indian recipe dataset) | `SELECT count(*) FROM recipe;` = 1000 |
| 1.8 | Dietary tag filtering on `GET /api/v1/recipes?diet=vegan&cuisine=south-indian` | tests cover filter combos |
| 1.9 | Recipe search with PostgreSQL full-text search (`tsvector` on name + description) | `?q=biryani` returns results |
| 1.10 | JWT auth: `/auth/signup`, `/auth/login`, `/auth/otp/send`, `/auth/otp/verify` | passwords hashed (argon2) |

### Frontend (Dev 33)

| # | Step | Deliverable |
|---|------|-------------|
| 1.11 | Design system: Tailwind config, Button/Input/Card primitives, brand palette (orange #E55A1E) | Storybook |
| 1.12 | Pages: `/`, `/recipes`, `/recipes/[slug]`, `/login`, `/signup` | renders against API |
| 1.13 | Recipe browse grid with dietary filter chips + cuisine sidebar | filters fire API calls |
| 1.14 | Recipe detail page with serving-size selector (2/4/6/10) → calls bundle generator | shows scaled quantities + price |
| 1.15 | Cart context + add-to-cart from recipe page | persists in `localStorage` then syncs |
| 1.16 | Authenticated user header + profile drawer | logout works |

**Phase-1 acceptance:** customer can sign up, browse 1,000 recipes, pick servings, and see a generated bundle with exact ingredient quantities and a total price.

---

## PHASE 2 — Health Packs, Dietician Verification, Calories (Weeks 5–8)

### Backend (Dev 32)

| # | Step | Deliverable |
|---|------|-------------|
| 2.1 | Models: `HealthPack`, `HealthPackRecipe`, extend `User` with `dietician` role | migration `0002_health_packs` |
| 2.2 | CRUD: `/api/v1/health-packs` with role-gated mutations (dietician/admin only) | RBAC tests |
| 2.3 | Endpoint `POST /api/v1/health-packs/{id}/certify` — sets `certified_at` + `dietician_id` | audit log row written |
| 2.4 | External Dietician API client (`app/integrations/dietician.py`) — verify registration number | mocked in tests |
| 2.5 | Calorie aggregation: `bundle.total_calories = sum(recipe.calories_per_serving × servings)` | shown on bundle response |
| 2.6 | Quarterly review job (Cloud Scheduler → endpoint) flagging stale packs | logs flagged packs |

### Frontend (Dev 33)

| # | Step | Deliverable |
|---|------|-------------|
| 2.7 | `/health-packs` listing + `/health-packs/[id]` detail with certified-dietician badge | renders correctly |
| 2.8 | **Dietician portal** at `/dietician` (gated by role): list packs, edit, certify, sign-off button | end-to-end happy path |
| 2.9 | Calorie counter widget on every bundle + per-serving breakdown | visible on cards + detail |
| 2.10 | Profile preferences: dietary tags + health conditions saved to backend | round-trips |

**Phase-2 acceptance:** dietician logs into portal, certifies a Diabetes pack; customer with diabetes flag sees personalised pack on home page.

---

## PHASE 3 — Subscriptions, Cooks, Cooking Videos (Weeks 9–12)

### Backend (Dev 32)

| # | Step | Deliverable |
|---|------|-------------|
| 3.1 | Models: `Subscription`, `SubscriptionDelivery`, `CommunityBundle`, `CommunityBundleIngredient`, `Review` | migration `0003_subscriptions_community` |
| 3.2 | Razorpay subscriptions integration: create plan, customer, subscription; webhook handler for `subscription.charged` | sandbox test passes |
| 3.3 | Cron (Cloud Scheduler) every Monday 06:00 IST → materialise next weekly delivery into an `order` | dry-run logs created |
| 3.4 | Pause / resume / cancel endpoints | state transitions tested |
| 3.5 | Community bundle CRUD with `qc_status` workflow (pending → approved → listed) | RBAC enforced |
| 3.6 | 10% commission calculation on every community bundle order_item | unit tests |
| 3.7 | QR code generation (`qrcode` lib) → stores PNG to GCS → URL on bundle | url returns 200 |
| 3.8 | SkillsDrome link stored on `recipe.skillsdrome_video_url`; QR encodes that URL | scan test on phone |
| 3.9 | Leftover suggestion engine: `GET /api/v1/recipes/{id}/leftover-suggestions` | returns ≥1 result for top 100 recipes |

### Frontend (Dev 33)

| # | Step | Deliverable |
|---|------|-------------|
| 3.10 | `/subscriptions` page: weekly + monthly cards, Razorpay checkout | live in sandbox |
| 3.11 | Subscription management: pause/resume/cancel + next-delivery preview | works against API |
| 3.12 | **Community bundle builder** at `/cook/bundles/new`: multi-step form (info → ingredients → instructions → price → submit for QC) | submits |
| 3.13 | Cook dashboard `/cook` with sales + earnings (after 10% commission) | numbers match backend |
| 3.14 | QR code shown on bundle detail; tap-to-watch video | opens SkillsDrome |

**Phase-3 acceptance:** customer subscribes to weekly plan, gets first auto-created order on Monday; a verified cook publishes a custom bundle that an admin approves.

---

## PHASE 4 — Mobile App, Logistics, Payments, Launch (Weeks 13–16)

### Backend (Dev 32)

| # | Step | Deliverable |
|---|------|-------------|
| 4.1 | Models: `Order`, `OrderItem`, `Payment`, `Shipment`, `Address`, `Cart`, `CartItem` | migration `0004_checkout` |
| 4.2 | Cart endpoints (add/remove/update/clear) | round-trip tests |
| 4.3 | Checkout flow: `POST /api/v1/orders` → creates order + Razorpay order + returns checkout payload | integration test |
| 4.4 | Razorpay payment webhook → marks `payment.status = captured`, transitions order → `paid` | signature verified |
| 4.5 | Shiprocket client (`app/integrations/shiprocket.py`): create shipment, fetch tracking | mocked tests |
| 4.6 | On `order.status = paid` → enqueue Shiprocket creation (Pub/Sub) → save `shipment.awb` | end-to-end test |
| 4.7 | Webhook `/api/v1/shiprocket/webhook` updates shipment status + notifies user | tested |
| 4.8 | Supplier traceability endpoint `GET /api/v1/bundle-items/{id}/supplier` | returns supplier info |
| 4.9 | Production hardening: rate limiting (slowapi), CORS lockdown, structured logging, Sentry | smoke test passes |

### Frontend + Mobile (Dev 33)

| # | Step | Deliverable |
|---|------|-------------|
| 4.10 | Web checkout: address picker, slot selector, Razorpay JS SDK | order placed end-to-end |
| 4.11 | Order history + tracking page (live Shiprocket status) | shows correct status |
| 4.12 | Flutter app: auth → browse → bundle detail → cart → checkout → orders → subscriptions | parity with web on core paths |
| 4.13 | Push notifications via FCM for: order placed, dispatched, delivered, subscription rebill | received on test device |
| 4.14 | App Store + Play Store submission assets (screenshots, description, privacy policy) | builds uploaded |
| 4.15 | Marketing pages, FAQ, T&C, refund policy | live |

**Phase-4 acceptance:** customer installs the app, browses recipes, places a paid order, sees Shiprocket tracking, and a subscription renews via Razorpay webhook.

---

## Cross-Project Integration

- **EduCIBIL (Project 1):** during cook onboarding, call `/educibil/score?user_id=...` to confirm credibility before granting `cook` role.
- **SkillsDrome (Project 2):** `recipe.skillsdrome_video_url` is the source of truth for QR codes.

Document shared API contracts in `docs/integrations/`.

---

## Testing Strategy

| Layer | Tool | Target |
|-------|------|--------|
| Backend unit | `pytest`, `pytest-asyncio` | ≥80% coverage on services + recipe engine |
| Backend integration | `pytest` + dockerised Postgres | every endpoint hit |
| Frontend unit | `vitest`, `@testing-library/react` | components + hooks |
| Frontend E2E | `Playwright` | signup → order golden path |
| Mobile | `flutter_test`, `integration_test` | golden path |
| Load | `locust` | 500 RPS sustained |

---

## Definition of Done (every story)

1. Migration applied + rollback tested
2. Pydantic schemas + OpenAPI updated
3. Unit + integration tests added, all green
4. PR reviewed by the other developer
5. Deployed to staging on Cloud Run
6. Logged + monitored in Cloud Logging / Sentry
7. PRD acceptance criteria visibly satisfied

---

## Launch Checklist (end of Week 16)

- [ ] All 1,000 recipes loaded + verified
- [ ] At least 5 health packs certified
- [ ] Razorpay live keys swapped in
- [ ] Shiprocket live account active
- [ ] App store + play store apps published
- [ ] Privacy policy + T&C live
- [ ] On-call rota set up
- [ ] Customer support email + WhatsApp number provisioned
- [ ] First 100 beta customers onboarded
