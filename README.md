# PriceDrop MVP

한국 시장 기준 첫 세로 MVP입니다.  
`Naver Shopping -> SQLite -> Drop Detection -> Telegram` 흐름을 먼저 고정해, 실제 가격 이력 저장과 딜 판정을 검증할 수 있게 만들었습니다.

```mermaid
flowchart LR
    A["Naver Shopping API"] --> B["Python Runner"]
    B --> C["SQLite Price History"]
    C --> D["Drop Detector"]
    D --> E["Telegram Publisher"]
```

## 한눈에 보기

| 항목 | 내용 |
| --- | --- |
| 현재 범위 | Naver Shopping 수집, SQLite 저장, 가격하락 판정, Telegram 발행 |
| 제외 범위 | 웹 UI, 결제, 글로벌 마켓, Claude AI 딜 심사 |
| 실행 방식 | Python CLI |
| 기본 카테고리 | `electronics` |
| 기본 임계치 | `20%` |

## 구조

| 경로 | 역할 |
| --- | --- |
| `src/pricedrop/app.py` | CLI 엔트리포인트와 전체 파이프라인 조립 |
| `src/pricedrop/config.py` | 환경변수 로드와 설정 검증 |
| `src/pricedrop/db/` | SQLite 스키마와 저장소 |
| `src/pricedrop/detection/` | 가격하락 판정 로직 |
| `src/pricedrop/providers/` | 외부 마켓 API 어댑터 |
| `src/pricedrop/publishing/` | Telegram 발행 어댑터 |
| `tests/` | 저장소, 판정, 파이프라인 검증 |

## 빠른 시작

1. `python -m venv .venv`
2. `.venv\Scripts\activate`
3. `pip install -e . pytest`
4. [`.env.example`](./.env.example) 값을 실제 값으로 채워 환경변수로 설정
5. 테스트 실행: `pytest -v`
6. 파이프라인 실행: `pricedrop --category electronics --limit 10 --db-path pricedrop.db`

## 현재 판정 규칙

| 규칙 | 동작 |
| --- | --- |
| 이력 부족 | 최근 이력이 부족하면 발행하지 않음 |
| 임계치 미달 | 카테고리 임계치보다 하락률이 낮으면 발행하지 않음 |
| 중복 딜 | 최근 더 좋거나 같은 가격 딜이 있으면 발행하지 않음 |
| 의심 할인 | 최근 급등 뒤 할인된 패턴이면 `suspicious`로 차단 |

## 다음 단계

1. n8n에서 이 CLI를 호출하도록 연결
2. Naver 외 공급자 추가
3. Claude 기반 AI 딜 심사 레이어 추가
4. Next.js 딜 피드 웹 구축

<details>
<summary>English</summary>

## Overview

This repository contains the first vertical MVP slice for the Korean market.  
It currently stabilizes the `Naver Shopping -> SQLite -> Drop Detection -> Telegram` flow so we can validate real price history storage and deal detection before expanding the product.

## Snapshot

| Item | Detail |
| --- | --- |
| Current scope | Naver Shopping ingestion, SQLite persistence, drop detection, Telegram publishing |
| Out of scope | Web UI, billing, global markets, Claude AI review |
| Runtime | Python CLI |
| Default category | `electronics` |
| Default threshold | `20%` |

## Project Structure

| Path | Role |
| --- | --- |
| `src/pricedrop/app.py` | CLI entrypoint and end-to-end pipeline wiring |
| `src/pricedrop/config.py` | Environment loading and validation |
| `src/pricedrop/db/` | SQLite schema and repository |
| `src/pricedrop/detection/` | Price-drop detection logic |
| `src/pricedrop/providers/` | External market adapters |
| `src/pricedrop/publishing/` | Telegram publishing adapter |
| `tests/` | Repository, detection, and pipeline verification |

## Quick Start

1. `python -m venv .venv`
2. `.venv\Scripts\activate`
3. `pip install -e . pytest`
4. Fill [`.env.example`](./.env.example) with real values and export them as environment variables
5. Run tests: `pytest -v`
6. Run the pipeline: `pricedrop --category electronics --limit 10 --db-path pricedrop.db`

## Current Detection Rules

| Rule | Behavior |
| --- | --- |
| Insufficient history | Skip publishing when there is not enough history |
| Below threshold | Skip when the drop percentage is under the category threshold |
| Duplicate deal | Skip when a recent equal or better published deal already exists |
| Suspicious inflation | Block a deal when the recent pattern looks like a price spike followed by a fake discount |

## Next Steps

1. Wire this CLI into n8n
2. Add providers beyond Naver
3. Add a Claude-based AI deal review layer
4. Build the Next.js deal feed web app

</details>
