# PriceDrop Phase 1 MVP Design

> Korean market first. One vertical slice that actually runs.
>
> 한국 시장 기준으로 먼저 세로 MVP를 완성한다. 실제로 도는 한 줄 파이프라인을 우선 만든다.

## Goal

한국 MVP의 첫 범위는 `Naver Shopping Electronics` 카테고리 상품을 수집하고, SQLite에 가격 이력을 저장한 뒤, 가격 하락 여부를 판정하고, 통과한 딜을 Telegram으로 발행하는 것이다. 웹, 결제, 다국가 확장은 이 MVP 바깥이다.

The first Korean MVP scope is to collect `Naver Shopping Electronics` products, persist price history in SQLite, detect price drops, and publish qualified deals to Telegram. Web, payments, and multi-country support are out of scope for this MVP.

## Recommended Approach

추천 접근은 `Python worker + SQLite + provider adapter + publisher interface` 구조다. n8n은 나중에 이 워커를 스케줄링하는 외부 오케스트레이터로 붙이고, 지금은 CLI 엔트리포인트로 먼저 파이프라인을 고정한다. 이 방식이 가장 빠르게 테스트 가능하고, API 공급자와 발행 채널을 나중에 늘리기 쉽다.

The recommended approach is a `Python worker + SQLite + provider adapter + publisher interface` structure. n8n will be added later as the external orchestrator; for now we stabilize the pipeline behind a CLI entrypoint. This is the fastest path to a testable MVP and leaves clean extension points for more providers and channels.

## Alternatives Considered

| Approach | 장점 | 단점 | Verdict |
| --- | --- | --- | --- |
| Python vertical slice | 빠른 구현, SQLite 친화적, 데이터/판정 로직 테스트 쉬움 | 웹은 아직 없음 | Recommended |
| Next.js first | 바로 보여줄 UI가 생김 | 핵심 가치인 수집/판정 엔진이 비어 있음 | Not now |
| n8n-first full workflow | 오케스트레이션 그림은 빨리 나옴 | 로직이 워크플로 안에 흩어져 테스트가 약해짐 | Later |

## Architecture

핵심은 얇은 엔트리포인트 하나가 네 단계를 순서대로 호출하는 구조다.

The core is a thin entrypoint that invokes four steps in order.

```mermaid
flowchart LR
    A["CLI Runner"] --> B["Naver Provider"]
    B --> C["SQLite Repository"]
    C --> D["Drop Detector"]
    D --> E["Deal Formatter"]
    E --> F["Telegram Publisher"]
    D --> G["Skip / Reason Log"]
```

## Components

| Component | Responsibility |
| --- | --- |
| `config` | `.env` 기반 설정 로드와 필수 값 검증 |
| `providers/naver.py` | Naver Shopping API 호출, 외부 응답을 내부 상품 모델로 변환 |
| `db/schema.py` | SQLite 스키마 생성 |
| `db/repository.py` | 상품/가격 이력/딜 기록 읽기 및 쓰기 |
| `detection/engine.py` | 평균 가격, 하락률, 임계치, 의심 플래그 계산 |
| `publishing/telegram.py` | 텔레그램 메시지 전송 |
| `app.py` | 전체 실행 순서 조립 |

## Data Model

초기 테이블은 세 개로 제한한다. 과한 정규화보다 MVP 운영 가시성을 우선한다.

The initial schema is limited to three tables. We optimize for MVP operability over heavy normalization.

| Table | Purpose | Key Columns |
| --- | --- | --- |
| `products` | 상품 메타데이터 | `provider_product_id`, `title`, `category`, `product_url` |
| `price_snapshots` | 시점별 가격 기록 | `product_id`, `captured_at`, `current_price`, `raw_payload_json` |
| `detected_deals` | 발행되었거나 보류된 딜 기록 | `product_id`, `captured_at`, `drop_pct`, `status`, `reason` |

## Detection Rules

초기 판정은 문서의 Layer 1과 Layer 2 일부만 구현한다. AI 심사는 Phase 1.5로 미룬다. 이유는 지금은 실제 가격 이력과 오탐 필터를 먼저 검증해야 하기 때문이다.

The initial detector implements Layer 1 and part of Layer 2 from the spec. AI judgment is deferred to Phase 1.5 because we first need to validate real history and false-positive filtering.

Rules:

1. 최근 30개 가격 이력이 없으면, 현재 스냅샷만 저장하고 판정은 보류한다.
2. `avg_30d_price` 대비 현재가 하락률이 카테고리 임계치 이상이면 후보가 된다.
3. 최근 7일 안에 가격이 15% 이상 급등한 뒤 할인된 패턴이면 `suspicious`로 기록하고 발행하지 않는다.
4. 동일 가격 또는 더 낮은 가격이 최근 14일 내 이미 발행되었으면 중복으로 간주하고 발행하지 않는다.

## Execution Flow

1. CLI가 카테고리와 수집 개수를 받는다.
2. Naver provider가 상품 목록을 조회한다.
3. 각 상품의 현재가를 `products`, `price_snapshots`에 upsert/insert 한다.
4. Detector가 최근 이력을 읽고 발행 여부를 결정한다.
5. 발행 대상이면 Telegram 메시지를 전송하고 `detected_deals`를 `published`로 저장한다.
6. 보류 대상이면 이유를 함께 기록한다.

## Error Handling

실패는 숨기지 않고 단계별로 남긴다. 전체 작업을 한 상품 실패로 중단하지 않는다.

Failures are surfaced, not hidden. A single-product failure does not stop the entire batch.

| Case | Behavior |
| --- | --- |
| Missing API credentials | 시작 시 즉시 실패 |
| Naver API temporary failure | 배치 실패로 반환, 상세 에러 출력 |
| Telegram send failure | 딜은 `publish_failed`로 저장 |
| Bad product payload | 해당 상품만 skip, 이유 기록 |

## Testing Strategy

테스트는 외부 API 없이 돌아야 한다. Provider와 publisher는 mock으로 고정하고, 판정 엔진과 저장소를 우선 검증한다.

Tests must run without external APIs. Provider and publisher are mocked; repository and detection logic are the priority.

| Test Area | Coverage |
| --- | --- |
| SQLite repository | 스키마 생성, upsert, 스냅샷 저장, 중복 딜 조회 |
| Detector | 임계치 통과, 데이터 부족, 의심 딜, 중복 딜 |
| Pipeline app | 상품 목록 입력 시 저장/판정/발행 순서 |

## Out of Scope

- Next.js 웹 UI
- 사용자 회원가입/로그인
- 결제 및 구독 티어
- 글로벌 마켓 통합
- Claude 기반 AI 딜 심사
- n8n 실연결

## Initial File Layout

```text
pricedrop/
  pyproject.toml
  src/pricedrop/
    app.py
    config.py
    models.py
    providers/naver.py
    db/schema.py
    db/repository.py
    detection/engine.py
    publishing/telegram.py
  tests/
    test_repository.py
    test_detection_engine.py
    test_app_pipeline.py
```
