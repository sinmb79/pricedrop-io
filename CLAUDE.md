# PriceDrop Project Context

## Overview

Korean-market price drop detection service. Naver Shopping에서 상품을 수집하고, 가격 하락을 감지해서 Telegram으로 알림을 보내는 파이프라인 + 웹 프론트엔드.

## Architecture

```
Naver Shopping API → Python CLI Pipeline → SQLite → Telegram Publisher
                                              ↓
                                    Next.js Web Frontend (read-only)
```

## Project Structure

```
price-drop/
├── src/pricedrop/           # Python pipeline (core)
│   ├── app.py               # CLI entrypoint, pipeline orchestration
│   ├── config.py            # Environment variable loader (NAVER_*, TELEGRAM_*)
│   ├── models.py            # Product, DetectionResult, PipelineSummary dataclasses
│   ├── providers/naver.py   # Naver Shopping API adapter
│   ├── db/
│   │   ├── schema.py        # SQLite schema (products, price_snapshots, detected_deals)
│   │   └── repository.py    # Data access layer (upsert, history, deals)
│   ├── detection/engine.py  # Price drop detection logic (threshold, suspicious, duplicate)
│   └── publishing/telegram.py  # Telegram bot message sender
├── tests/                   # pytest tests (13 tests, all passing)
│   ├── test_repository.py
│   ├── test_detection_engine.py
│   └── test_app_pipeline.py
├── web/                     # Next.js 16 frontend (TypeScript + Tailwind CSS)
│   ├── src/
│   │   ├── app/
│   │   │   ├── layout.tsx        # Root layout (Korean locale)
│   │   │   ├── page.tsx          # Deal feed home (Server Component)
│   │   │   ├── deals/[id]/page.tsx  # Deal detail page
│   │   │   └── api/deals/        # REST API routes
│   │   ├── lib/
│   │   │   ├── db.ts             # better-sqlite3 singleton (readonly, WAL)
│   │   │   ├── queries.ts        # SQL query functions
│   │   │   ├── types.ts          # TypeScript interfaces
│   │   │   └── format.ts         # KRW formatting, date, drop% helpers
│   │   └── components/           # DealCard, StatusFilter, Pagination, etc.
│   └── package.json
├── docs/superpowers/
│   ├── specs/2026-04-11-pricedrop-phase1-mvp-design.md  # Design spec
│   └── plans/2026-04-11-pricedrop-phase1-mvp.md         # Implementation plan
├── pyproject.toml
├── .env.example
└── README.md
```

## Tech Stack

- **Pipeline**: Python 3.12+, requests, SQLite
- **Web**: Next.js 16 (App Router), TypeScript, Tailwind CSS, better-sqlite3
- **Database**: SQLite (shared between Python writer and Next.js reader)
- **APIs**: Naver Shopping Search API, Telegram Bot API

## Database Schema

3 tables in SQLite (`pricedrop.db`):

- **products**: id, provider_product_id (UNIQUE), title, category, product_url
- **price_snapshots**: id, product_id (FK), captured_at (TEXT), current_price (INT), raw_payload_json
- **detected_deals**: id, product_id (FK), captured_at, price (INT), drop_pct (REAL), status (TEXT: published/skipped), reason (TEXT)

## Detection Rules

1. Minimum 3 price history entries required (`minimum_history=3`)
2. Drop percentage = `(avg_price - current_price) / avg_price * 100`
3. Default threshold: `electronics` = 20%
4. Suspicious inflation filter: price spike ≥15% then drop to floor blocks publishing
5. Duplicate deal filter: same or lower price already published in 14 days

Reason values: `new-drop`, `insufficient-history`, `duplicate-deal`, `suspicious-inflation`, `below-threshold`

## Environment Variables

```
NAVER_CLIENT_ID=       # Naver Developers API key
NAVER_CLIENT_SECRET=   # Naver Developers API secret
TELEGRAM_BOT_TOKEN=    # Telegram @BotFather token
TELEGRAM_CHAT_ID=      # Target chat/channel ID
PRICEDROP_DB_PATH=     # (web only) SQLite path, default: ../pricedrop.db
```

## Commands

```bash
# Python tests
cd price-drop && pytest -v

# Run pipeline
set -a && source .env && set +a
pricedrop --category electronics --limit 10 --db-path pricedrop.db

# Web dev server
cd web && npm run dev   # http://localhost:3000
```

## Current Status (2026-04-12)

- [x] Phase 1 MVP pipeline complete (Naver → SQLite → Detector → Telegram)
- [x] 13 pytest tests passing
- [x] Next.js deal feed web frontend (card grid, filter, detail page)
- [x] Bug fix: repository.py `recent_history()` and `has_recent_better_deal()` now filter by days
- [x] Naver API + Telegram API keys configured in .env
- [x] Pipeline tested with real Naver data (Korean search terms: 노트북, 갤럭시 S25, 에어팟)
- [ ] Periodic scheduling (n8n or cron) — not yet set up
- [ ] Claude AI deal review layer (Phase 1.5)
- [ ] Additional providers beyond Naver

## Key Design Decisions

1. **Pipeline saves snapshot AFTER evaluation** — intentional. First run always yields `insufficient-history`.
2. **Web reads SQLite in read-only mode with WAL** — no write conflicts with Python pipeline.
3. **Search queries should be in Korean** — English terms like "electronics" return irrelevant products on Naver.
4. **Server Components fetch data directly** — no client-side loading. API routes exist for future use.

## Known Issues

- First 3 pipeline runs for a new product always result in `insufficient-history` (need ≥3 snapshots)
- Same-price repeated runs produce 0% drop → `below-threshold`. Real price drops require time between runs.
