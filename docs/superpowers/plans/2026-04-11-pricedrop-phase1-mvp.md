# PriceDrop Phase 1 MVP Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a runnable Korean-market MVP that fetches Naver products, stores price history in SQLite, detects price drops, and publishes qualifying deals to Telegram.

**Architecture:** Use a Python package with a small CLI entrypoint, a provider adapter for Naver, a SQLite repository, a pure detection engine, and a publisher interface for Telegram. Keep orchestration local now so n8n can call the same entrypoint later.

**Tech Stack:** Python 3.12+, pytest, SQLite, requests, python-dotenv

---

### Task 1: Scaffold the Python package

**Files:**
- Create: `C:\Users\sinmb\workspace\price-drop\pyproject.toml`
- Create: `C:\Users\sinmb\workspace\price-drop\src\pricedrop\__init__.py`
- Create: `C:\Users\sinmb\workspace\price-drop\src\pricedrop\app.py`
- Create: `C:\Users\sinmb\workspace\price-drop\src\pricedrop\models.py`
- Create: `C:\Users\sinmb\workspace\price-drop\tests\test_app_pipeline.py`

- [ ] **Step 1: Write the failing pipeline smoke test**
- [ ] **Step 2: Run `pytest tests/test_app_pipeline.py -v` and confirm failure**
- [ ] **Step 3: Add package metadata and a minimal pipeline entrypoint**
- [ ] **Step 4: Run the smoke test again and confirm pass**

### Task 2: Add SQLite schema and repository

**Files:**
- Create: `C:\Users\sinmb\workspace\price-drop\src\pricedrop\db\__init__.py`
- Create: `C:\Users\sinmb\workspace\price-drop\src\pricedrop\db\schema.py`
- Create: `C:\Users\sinmb\workspace\price-drop\src\pricedrop\db\repository.py`
- Create: `C:\Users\sinmb\workspace\price-drop\tests\test_repository.py`

- [ ] **Step 1: Write failing tests for schema creation, product upsert, and snapshot insert**
- [ ] **Step 2: Run `pytest tests/test_repository.py -v` and confirm failure**
- [ ] **Step 3: Implement minimal repository code**
- [ ] **Step 4: Run repository tests and confirm pass**

### Task 3: Add drop detection engine

**Files:**
- Create: `C:\Users\sinmb\workspace\price-drop\src\pricedrop\detection\__init__.py`
- Create: `C:\Users\sinmb\workspace\price-drop\src\pricedrop\detection\engine.py`
- Create: `C:\Users\sinmb\workspace\price-drop\tests\test_detection_engine.py`

- [ ] **Step 1: Write failing tests for insufficient history, threshold pass, suspicious inflation, and duplicate deal suppression**
- [ ] **Step 2: Run `pytest tests/test_detection_engine.py -v` and confirm failure**
- [ ] **Step 3: Implement the pure detection engine**
- [ ] **Step 4: Run detector tests and confirm pass**

### Task 4: Add provider and publisher interfaces

**Files:**
- Create: `C:\Users\sinmb\workspace\price-drop\src\pricedrop\config.py`
- Create: `C:\Users\sinmb\workspace\price-drop\src\pricedrop\providers\__init__.py`
- Create: `C:\Users\sinmb\workspace\price-drop\src\pricedrop\providers\naver.py`
- Create: `C:\Users\sinmb\workspace\price-drop\src\pricedrop\publishing\__init__.py`
- Create: `C:\Users\sinmb\workspace\price-drop\src\pricedrop\publishing\telegram.py`
- Modify: `C:\Users\sinmb\workspace\price-drop\tests\test_app_pipeline.py`

- [ ] **Step 1: Extend the pipeline test to cover provider and publisher contracts**
- [ ] **Step 2: Run `pytest tests/test_app_pipeline.py -v` and confirm failure**
- [ ] **Step 3: Implement environment-backed config, Naver provider skeleton, and Telegram publisher**
- [ ] **Step 4: Run pipeline tests and confirm pass**

### Task 5: Wire the full MVP flow and developer docs

**Files:**
- Modify: `C:\Users\sinmb\workspace\price-drop\src\pricedrop\app.py`
- Create: `C:\Users\sinmb\workspace\price-drop\.env.example`
- Create: `C:\Users\sinmb\workspace\price-drop\README.md`

- [ ] **Step 1: Write or extend failing tests for end-to-end in-process flow**
- [ ] **Step 2: Run `pytest -v` and confirm targeted failures**
- [ ] **Step 3: Finish CLI orchestration and add setup/run documentation**
- [ ] **Step 4: Run `pytest -v` and confirm full pass**
