---
id: SYS-001
type: system
title: Cấu trúc runtime và codebase (backend, frontend, Docker)
status: approved
version: 7
source_version: 7
updated: 2026-12-28
lang: vi
links: [ADR-0001, ADR-0002, ADR-0003, ADR-0004, ADR-0006]
---

# SYS-001 Cấu trúc runtime và codebase (backend, frontend, Docker)

## Tóm tắt
Một repository chứa:
- **backend FastAPI**: modular monolith, tổ chức theo feature, chia layer bên trong mỗi feature;
- **frontend Next.js**: đóng vai BFF, nên trình duyệt chỉ nói chuyện với Next.js;
- **PostgreSQL**;
- một stack **Docker Compose** chạy trên một server, phía sau **Nginx**.

Các yếu tố dẫn dắt:
- team nhỏ;
- một đích deploy: một VM chạy Docker Compose (người dùng quyết ngày 2026-12-09);
- hợp đồng API thay đổi cùng UI trong một pull request;
- luật do công cụ enforce, không chỉ là quy ước.

Đánh đổi chính: mỗi tầng chỉ một deployable để vận hành đơn giản. Sau này có thể tách service theo
ranh giới feature sẵn có (ADR-0002, điều kiện đảo).

Chưa có REQ nào. Các yếu tố trên là ràng buộc, không phải yêu cầu. Yêu cầu phi chức năng mà REQ
thêm sau (scale, độ sẵn sàng) sẽ được ánh xạ ở §Thuộc tính chất lượng.

## Hiện trạng (2026-12-09, commit baseline a232981)
| Mảng | Trạng thái | Bằng chứng |
|---|---|---|
| Backend | app factory FastAPI, router → service → repository, cây lỗi (problem+json), i18n EN/VI, middleware request id và header bảo mật; **chưa có feature nào** | `backend/src/app/main.py`, `backend/src/app/features/__init__.py` |
| Gate backend | ruff, mypy strict, pyguard (layer, magic value, tên test), pytest coverage ≥ 90% (104 test, 95%) | `backend/pyproject.toml` |
| Frontend | **chưa có trong repo**. Template `fk-frontend/scaffold` đã có và đã kiểm e2e trong một project nháp | `.claude/skills/fk-frontend/scaffold/template/` |
| Docker | `backend/docker-compose.yml` chỉ chạy PostgreSQL; chưa có Dockerfile; chưa có proxy | `backend/docker-compose.yml` |
| Logging | text thường, `%(asctime)s %(levelname)s %(name)s %(message)s`; trace id **không** có trong dòng log | `backend/src/app/core/logging.py:9` |
| CI | chưa có (chưa có git remote) | — |

## Bối cảnh
```mermaid
flowchart LR
  user([Trình duyệt người dùng]) -->|HTTPS 443| sys["Ứng dụng FKSkills"]
  ops([Người vận hành]) -->|SSH, docker compose| sys
  sys -->|ACME HTTP-01| le["Let's Encrypt"]
```

## Container
```mermaid
flowchart LR
  user([Trình duyệt]) -->|HTTPS| nginx
  subgraph host["Docker host (compose project fkskills)"]
    subgraph edge["network: edge"]
      nginx["nginx<br/>TLS, HTTP→HTTPS"]
      certbot["certbot<br/>vòng renew"]
    end
    subgraph app["network: app (internal)"]
      web["web<br/>Next.js standalone :3000"]
      api["api<br/>FastAPI uvicorn :8000"]
    end
    subgraph data["network: data (internal)"]
      db[("db<br/>PostgreSQL 17")]
      migrate["migrate<br/>alembic upgrade head (chạy một lần)"]
    end
  end
  nginx -->|HTTP| web
  web -->|"HTTP JSON + Bearer (BFF)"| api
  api -->|SQL| db
  migrate -->|DDL| db
```

| Container | Công nghệ | Trách nhiệm | Sở hữu dữ liệu | Network | Port public (prod) |
|---|---|---|---|---|---|
| nginx | nginx:1.29-alpine | kết thúc TLS, chuyển HTTP→HTTPS, gzip, giới hạn kích thước request và timeout, proxy tới web | chứng chỉ (volume, chỉ đọc) | edge | 80, 443 |
| certbot | certbot/certbot | cấp và gia hạn chứng chỉ (webroot) | chứng chỉ (volume) | edge | — |
| web | Node 24 + Next.js 16 standalone | trang, Server Action, cookie session BFF, CSP | không | edge, app | — |
| api | Python 3.12 + FastAPI + uvicorn | quy tắc nghiệp vụ, kiểm tra hợp lệ, lưu trữ | toàn bộ dữ liệu nghiệp vụ | app, data | — |
| migrate | image của api | `alembic upgrade head` rồi thoát với mã 0 | schema | data | — |
| db | postgres:17 | lưu trữ | volume `db-data` | data | — |

**API không truy cập được từ internet.** Chỉ `web` gọi nó, theo vai BFF (ADR-0003). `/docs` và
`/openapi.json` tắt ở production (`Settings.docs_enabled`).

## Cấu trúc codebase

### Cây repository
```
FKSkills/
  AGENTS.md                 skill hoặc agent nào nhận yêu cầu, Conventions (lệnh, luật)
  Makefile                  lệnh chuẩn: up, down, check, check-backend, check-frontend, types
  compose.yaml              stack nền: db, migrate, api, web (image, network, healthcheck; không mở port host)
  compose.override.yaml     dev (tự merge): port host trên 127.0.0.1, bind mount, reload
  compose.prod.yaml         prod: nginx + certbot, chính sách restart, giới hạn, file env
  infra/
    nginx/                  nginx.conf, conf.d/app.conf (TLS, proxy, giới hạn), snippets/
    env/                    *.env.example theo service và môi trường; *.env thật bị git ignore
  backend/                  service FastAPI (ADR-0002); Dockerfile, .dockerignore, .importlinter
  frontend/                 app Next.js (ADR-0003); Dockerfile, .dockerignore, .dependency-cruiser.cjs
  specs/                    REQ, ADR, SYS, TASK… (fk-workspace)
  tests/kit/                test cho script của bộ kit agent
  .claude/                  agent và skill (bộ kit)
```

### Backend (`backend/`)
```
src/app/
  main.py                   composition root: create_app(settings) nối middleware, handler, router
  core/                     platform nhẹ framework: config, constants, i18n, logging, middleware, pagination
  db/                       engine/session, Base + timestamps, Transaction, base repository, map constraint → lỗi
  errors/                   cây AppError, schema problem+json, exception handler, response OpenAPI
  api/                      api_router (include router của từng feature), dependency dùng chung, health, tham số phân trang
  features/<feature>/       một năng lực nghiệp vụ (sinh bởi fk-backend/feature):
    __init__.py             giao diện public cho feature khác: chỉ export có chủ đích (thường là service và schema đọc)
    constants.py            giới hạn, tên, tên constraint
    models.py               bảng SQLAlchemy
    schemas.py              Pydantic Create/Update/Read
    errors.py               mỗi lỗi một lớp AppError (code, status, thông điệp EN/VI)
    repository.py           Protocol + bản cài đặt SQLAlchemy
    service.py              use case (class); raise AppError; commit qua Transaction
    dependencies.py         nối dây: nơi duy nhất gọi tên lớp cụ thể
    router.py               HTTP: path, status, response_model, responses=
tests/
  unit/                     không I/O; service với repository AsyncMock dựng từ Protocol
  api/                      httpx gọi app với PostgreSQL thật (Testcontainers)
  conftest.py               fixture: database, app, client, session, dọn dẹp
migrations/                 Alembic; mỗi thay đổi schema một revision, có review
```

### Frontend (`frontend/`, từ fk-frontend/scaffold)
```
src/
  proxy.ts                  CSP nonce theo request, x-request-id, chỉ redirect lạc quan
  app/                      chỉ route: page/layout/loading/error/not-found; không có logic nghiệp vụ
  features/<feature>/       constants, dal.ts (server-only), actions.ts ("use server"), components/
  components/ui/            primitive dễ tiếp cận (không truy cập dữ liệu, không import feature)
  lib/                      api client (server-only), errors, form state, session, env, csp, pagination, navigation
  i18n/, messages/          config next-intl; en.json và vi.json với key có kiểu
tests/unit, tests/e2e       Vitest + Testing Library; Playwright + axe
```

### Phụ thuộc được phép
```mermaid
flowchart TD
  subgraph BE["backend: app"]
    main --> api_pkg["api"]
    api_pkg --> router
    router --> deps["dependencies"]
    deps --> service
    deps --> repo["repository"]
    service --> repo
    repo --> models
    router --> schemas
    service --> schemas
    service --> ferrors["errors của feature"]
    plat["core · db · errors (platform)"]
  end
  router -.-> plat
  service -.-> plat
  repo -.-> plat
  subgraph FE["frontend: src"]
    approutes["app (route)"] --> feat["features/x"]
    approutes --> ui["components/ui"]
    feat --> ui
    feat --> lib
    approutes --> lib
  end
```
Mũi tên liền nghĩa là "được import". Mũi tên chấm nghĩa là "được import platform". Không có mũi tên
nghĩa là bị cấm.

| # | Luật | Lý do | Enforce bằng |
|---|---|---|---|
| B1 | Trong feature: router → dependencies → service → repository → models. Schema dùng bởi router và service. Không import ngược lên | tách layer để HTTP và SQL không lẫn vào quy tắc nghiệp vụ | `pyguard` LAYER + import-linter `layers` trên `app.features.*` |
| B2 | `service.py` không import `fastapi` hay `sqlalchemy`; `router.py` không import `sqlalchemy` | service test được bằng mock thuần | `pyguard` LAYER (đã có) + import-linter `forbidden` (mới) |
| B3 | Platform (`app.core`, `app.db`, `app.errors`) không bao giờ import `app.features` hay `app.api`. Một ngoại lệ: `app.db.models` (registry model của Alembic) import `models` của từng feature (CR-001) | platform tái dùng được và không có vòng | import-linter `forbidden` |
| B4 | Feature chỉ import feature khác qua package gốc (`from app.features.orders import OrderService`), không bao giờ import phần bên trong | feature tự do đổi bên trong | import-linter `independence` trên `app.features.*`, mỗi import chéo được phép ghi trong `ignore_imports` kèm ADR. Wildcard đã kiểm ngày 2026-12-09: cả bốn contract fail khi cài sẵn vi phạm |
| B5 | Chỉ `dependencies.py` và `main.py` gọi tên lớp repository cụ thể | dependency injection, thay được khi test | `pyguard` OOP (đã có) |
| F1 | `app/` được import `features`, `components`, `lib`, `i18n`; không ai import `app/` | route giữ mỏng | dependency-cruiser `no-import-of-routes` |
| F2 | `components/ui` không import `features/` hay `lib/api`, `lib/auth`, `lib/env` | primitive chỉ lo hiển thị | dependency-cruiser `ui-is-presentational` |
| F3 | `features/A` không bao giờ import `features/B` | feature độc lập; khi hai feature cần chung thì đưa vào `components/` hoặc `lib/` | dependency-cruiser `features-independent` |
| F4 | File `"use client"` không import module server-only (DAL, API client, session, env, `next/headers`) | secret và token ở lại phía server | `nextguard` NG002 (đã có) |
| F5 | Không có vòng import | — | dependency-cruiser `no-circular` |
| D1 | Ở production chỉ nginx mở port; `db` và `api` nằm trên network internal | API và DB không bị lộ (BFF) | review compose + kiểm trong `make check-compose` (`docker compose -f compose.yaml -f compose.prod.yaml config` chỉ được có `ports` ở nginx) |

Config enforce:

`backend/.importlinter`:
```ini
# Dependency rules B1-B4 of SYS-001 (run: uv run lint-imports).
# A cross-feature import is allowed only through the other feature's package root,
# listed under ignore_imports of features-independent with the ADR that allows it.
[importlinter]
root_package = app
include_external_packages = True

[importlinter:contract:platform]
name = Platform does not depend on features or the HTTP layer
type = forbidden
source_modules =
    app.core
    app.db
    app.errors
forbidden_modules =
    app.features
    app.api
# app.db.models is the model registry Alembic autogenerate reads; fk-backend/feature adds
# one import per feature there. It imports models only (CR-001).
ignore_imports =
    app.db.models -> app.features.*.models
# No feature yet means nothing to match; that is fine.
unmatched_ignore_imports_alerting = none

[importlinter:contract:service-purity]
name = Services do not import web or ORM frameworks
type = forbidden
source_modules =
    app.features.*.service
forbidden_modules =
    fastapi
    sqlalchemy
allow_indirect_imports = True

[importlinter:contract:feature-layers]
name = Layers inside each feature (router > dependencies > service > repository > models)
type = layers
containers =
    app.features.*
layers =
    (router)
    (dependencies)
    (service)
    (repository)
    (models)

[importlinter:contract:features-independent]
name = Features are independent (allowed cross-feature imports listed with their ADR)
type = independence
modules =
    app.features.*
ignore_imports =
```

`frontend/.dependency-cruiser.cjs` (các luật chính):
```js
module.exports = {
  forbidden: [
    { name: "no-circular", severity: "error", from: {}, to: { circular: true } },
    { name: "no-import-of-routes", severity: "error", from: { pathNot: "^src/app/" }, to: { path: "^src/app/" } },
    { name: "ui-is-presentational", severity: "error", from: { path: "^src/components/ui/" },
      to: { path: ["^src/features/", "^src/lib/(api|auth|env)"] } },
    { name: "features-independent", severity: "error", from: { path: "^src/features/([^/]+)/" },
      to: { path: "^src/features/", pathNot: "^src/features/$1/" } },
  ],
  options: { tsConfig: { fileName: "tsconfig.json" }, doNotFollow: { path: "node_modules" } },
};
```

Triển khai theo hướng dẫn enforcement: mỗi luật mới bắt đầu ở chế độ chỉ báo cáo, sửa các vi phạm
hiện có, rồi mới chuyển sang chặn. Hiện backend chưa có feature và frontend chưa tồn tại, nên mọi
luật có thể chặn ngay từ đầu.

### Quy ước xuyên suốt
| Vấn đề | Quyết định | Ví dụ chuẩn |
|---|---|---|
| Lỗi (backend) | mỗi lỗi một lớp `AppError` (code, HTTP status, thông điệp EN/VI); service raise; một handler chuyển sang problem+json RFC 9457; constraint DB được map theo tên | `backend/src/app/errors/common.py`, `backend/src/app/db/errors.py` |
| Lỗi (frontend) | `callApi` biến non-2xx thành `ApiError`; action trả `toErrorState(...)`; lỗi bất ngờ tới `error.tsx` | `frontend/src/lib/api/call.ts`, `frontend/src/lib/actions/form-state.ts` |
| Logging và tracing | chỉ stdout (Docker thu); mỗi sự kiện một dòng; `X-Request-ID` do proxy web tạo, chuyển tiếp tới API và trả lại. **Thay đổi:** thêm `trace_id` vào mọi dòng log backend (contextvar do `RequestContextMiddleware` đặt) và chuyển sang JSON lines ở production | `backend/src/app/core/middleware.py` |
| Cấu hình và secret | backend: `pydantic-settings` với prefix `APP_`; frontend: `lib/env.ts` (zod, server-only); compose: `env_file: infra/env/<service>.<env>.env` (git ignore, mode 600); `NEXT_PUBLIC_*` chỉ cho giá trị public | `backend/src/app/core/config.py`, `infra/env/api.prod.env.example` |
| Kiểm tra hợp lệ ở ranh giới tin cậy | backend là nguồn sự thật (schema Pydantic cộng quy tắc service); frontend dùng `noValidate` và hiển thị code lỗi theo field của backend; nginx giới hạn kích thước body (`client_max_body_size 2m`) | `backend/src/app/features/<x>/schemas.py` |
| Đặt tên | Python: module `snake_case`, class `PascalCase`, test `test_should_<expectation>_when_<conditions>` trong `Test*`; TS: file `kebab-case.ts(x)`, component `PascalCase`, test `it("should … when …")`; thư mục feature = tên entity số ít snake_case ở cả hai tầng; route = số nhiều kebab-case | generator `fk-backend/feature`, `fk-frontend/screen` |
| Async và đồng thời | backend: async từ đầu tới cuối (asyncpg, mỗi request một `AsyncSession`, `Transaction` commit một lần mỗi use case); không I/O chặn trong handler (`asyncio.to_thread` nếu bắt buộc); tính duy nhất do constraint DB đảm bảo, không do kiểm tra trước; frontend: Server Component lấy dữ liệu song song (`Promise.all`), thay đổi dữ liệu qua Server Action | `backend/src/app/db/transaction.py` |
| Ngày giờ và tiền | DB `timestamptz` (UTC); API ISO 8601 có offset; hiển thị theo `Asia/Ho_Chi_Minh` qua next-intl; tiền là `Decimal` trong Python, `NUMERIC(p,s)` trong DB, **chuỗi** trong JSON, kèm mã tiền tệ; VND 0 chữ số thập phân | `backend/src/app/db/base.py` (timestamps) |
| Hợp đồng API | OpenAPI của FastAPI là hợp đồng; `npm run api:types` sinh lại `frontend/src/lib/api/schema.d.ts`; `make types` dựng OpenAPI offline từ `create_app` (không cần api chạy) rồi sinh lại; `make check-types` fail khi type lệch (CR-002) | `frontend/src/lib/api/client.ts` |

### Chiến lược kiểm thử
| Mức | Kiểm gì | Ở đâu | Ngân sách thời gian |
|---|---|---|---|
| Unit (backend) | service, schema, mapper, middleware; repository được mock từ Protocol | `backend/tests/unit` | < 5 giây tổng |
| API / tích hợp (backend) | route với PostgreSQL thật (Testcontainers): hợp đồng, lỗi, constraint, migration lên và xuống | `backend/tests/api` | < 60 giây |
| Unit và component (frontend) | lib, DAL và action (client mock), component với Testing Library | `frontend/tests/unit` | < 20 giây |
| E2E (toàn stack) | các hành trình quan trọng kèm axe, chạy với `docker compose up` (web + api + db) | `frontend/tests/e2e` (`E2E_BACKEND=1`) | < 3 phút, Chromium trước khi merge; mọi trình duyệt chạy hằng đêm |
| Smoke container | image build được; healthcheck xanh; `headercheck --prod` qua nginx với chứng chỉ tự ký | `make smoke` | < 3 phút |

Dữ liệu test là dữ liệu giả do fixture và factory quản lý. Mỗi test tự dọn dẹp sau khi chạy. Không
bao giờ dùng dữ liệu production.

### Gate chất lượng
| Gate | Make target | Lệnh | Ở đâu |
|---|---|---|---|
| Lint backend | `lint-backend` | `ruff check .` | pre-commit, CI |
| Code style backend | `format-backend` | `ruff format --check .` | pre-commit, CI |
| Type backend | `typecheck-backend` | `mypy` (strict) | CI |
| Luật backend | `rules-backend` | `pyguard.py .` + `lint-imports` | CI |
| Unit test backend | `test-backend-unit` | `pytest -m "not integration"` | CI |
| Integration test backend | `test-backend-integration` | `pytest -m integration --cov-append` (PostgreSQL qua testcontainers) | CI |
| Coverage backend ≥ 90% (branch, unit + integration) | `coverage-backend` | `coverage report --fail-under=90` | CI |
| Lint frontend | `lint-frontend` | `eslint --max-warnings=0` | pre-commit, CI |
| Code style frontend | `format-frontend` | `prettier --check .` | CI |
| Type frontend | `typecheck-frontend` | `tsc --noEmit` | CI |
| Unit test frontend và coverage ≥ 90% | `test-frontend-unit` | `vitest run --coverage` | CI |
| Luật frontend | `rules-frontend` | `depcruise` + `nextguard.py` | CI |
| Build frontend | `build-frontend` | `next build` | CI |
| Type API khớp backend | `check-types` | `infra/scripts/api_types.sh check` | CI |
| Compose hợp lệ và luật port (D1) | `check-compose` | `docker compose config` + `check_compose_ports.py` | CI |
| Shell script | `lint-shell` | shellcheck (warning và error), image đã pin | CI |
| Dockerfile | `lint-docker` | hadolint, image đã pin | CI |
| Python của kit và infra: lint và style | `lint-kit` | `ruff check .` + `ruff format --check .` | CI |
| Test kit | `test-kit` | `pytest -m "not slow"` | CI |
| Quét secret và bảo mật | `scan-secrets` | `secscan.py scan . --fail-on high` | CI |
| Quy ước nhánh và commit | — | `gitflow.py check-range <nhánh> <base>..<head>` | hook và `gitflow.py verify` trước khi push, CI (pull request) |
| E2E (Playwright + axe) | `e2e` | stack dev + `playwright test` | CI (mọi pull request và push) |
| Image và smoke | `smoke` | `infra/scripts/smoke.sh` | CI (pull request vào main hoặc `release/**`, push lên main, tag `v*`), trước khi deploy |
| Tất cả ở trên trừ quy ước, e2e và smoke | `check` (qua `check-backend`, `check-frontend`, `check-kit`, `check-infra`) | | ở máy, trước khi push |

CI là GitHub Actions (`.github/workflows/ci.yml`, CR-003). Mỗi mảng một job và **mỗi gate một bước có tên**, mỗi bước gọi
đúng Makefile target ở trên, nên check đỏ nói rõ cái gì hỏng, và CI với máy dev chạy cùng lệnh (CR-004). Mỗi job ghi số
test và coverage vào job summary của GitHub (`infra/scripts/ci_summary.py`) và tải báo cáo JUnit lên khi fail. Action và
image linter pin theo digest; token của workflow chỉ đọc; không dùng secret. `tests/kit/test_ci_workflow.py` fail khi một
gate của `make check` không có bước riêng. Các job là required status check trong branch protection của `develop` và `main`.
Khi GitHub không chạy được chúng (hết credit), `make check` và `make e2e` chạy ở máy thay thế, và commit merge ghi lại
điều đó (ADR-0006).

### Quy ước cho agent (chép vào AGENTS.md sau khi duyệt)
- Bố cục: feature backend nằm ở `backend/src/app/features/<feature>/` (sinh bằng `fk-backend/feature`);
  feature frontend ở `frontend/src/features/<feature>/` cùng route ở `frontend/src/app/<route>/`
  (`fk-frontend/screen`).
- Luật phụ thuộc B1-B5, F1-F5, D1 (SYS-001). Không bao giờ thêm dòng `ignore_imports` hay ngoại lệ
  dependency-cruiser khi chưa có ADR.
- Ví dụ chuẩn: các file trong §Quy ước xuyên suốt.
- Lệnh: `make up`, `make check`, `make types`, `make e2e`.

## Giao diện kết nối
| Từ → Tới | Giao thức | Hợp đồng | Đồng bộ/bất đồng bộ | Xác thực |
|---|---|---|---|---|
| Trình duyệt → nginx → web | HTTPS (HTTP/2) | trang, Server Action (POST) | đồng bộ | cookie session httpOnly (BFF) |
| web → api | HTTP/1.1 JSON trên network nội bộ | OpenAPI của FastAPI → `schema.d.ts` | đồng bộ | `Authorization: Bearer` (lấy từ session), `Accept-Language`, `X-Request-ID` |
| api → db | giao thức PostgreSQL | migration Alembic | đồng bộ | user DB của app (quyền tối thiểu, không phải superuser) |

## Thuộc tính chất lượng
| Yếu tố | Chiến thuật | Kiểm chứng bằng |
|---|---|---|
| Thay đổi cục bộ | thư mục theo feature ở cả hai tầng; generator sinh trọn lát cắt | luật B1-B5, F1-F5 trong CI |
| Bảo mật | BFF; chỉ nginx public; CSP nonce; header bảo mật ở cả hai tầng; container không chạy root; secret trong file env bị git ignore | `nextguard`, `secscan`, `headercheck --prod`, kiểm D1 |
| Vận hành trên một VM | healthcheck; `restart: unless-stopped`; migration chạy một lần trước api; log stdout có trace id | `make smoke` |
| Phản hồi nhanh | unit test không I/O; Testcontainers chỉ ở mức API; ngân sách thời gian theo mức | thời gian chạy CI |

## Vấn đề xuyên suốt
- **Xác thực/phân quyền:** cookie session của web (httpOnly) mang token backend ở phía server.
  Backend kiểm quyền mọi request. proxy.ts chỉ kiểm lạc quan. Chưa có đăng nhập; thêm khi có REQ.
- **Cấu hình và secret:** xem §Quy ước xuyên suốt. File env production chỉ nằm trên server
  (mode 600), cạnh mỗi file có một bản `.example` không chứa secret.
- **Quan sát hệ thống:** log stdout (`docker compose logs`) có trace id từ đầu tới cuối, cộng
  healthcheck. Metric và tracing (OpenTelemetry) có thể thêm sau qua REQ.
- **Lỗi, retry, idempotency:** problem+json có code và trace id. web → api không tự retry các thao
  tác thay đổi dữ liệu. Tính duy nhất do constraint DB đảm bảo.
- **Quyền riêng tư / PII:** chưa lưu PII. Log không bao giờ chứa token hay mật khẩu (secscan SPY012).

## Triển khai
- **Môi trường:**
  - *dev*: `compose.yaml` + `compose.override.yaml`, `docker compose up` tự merge (`make up`). Dev chạy image web production; hot reload frontend dùng `npm run dev` trên máy. Network `app` và `data` chỉ internal trong `compose.prod.yaml` vì dev mở port trên 127.0.0.1 (CR-001);
  - *prod*: `docker compose -f compose.yaml -f compose.prod.yaml up -d --build` trên một VM.
- **Image** (ADR-0004):
  - multi-stage, không chạy root, base image được pin;
  - backend: uv `--frozen --no-dev` có bytecode;
  - frontend: Next.js `output: "standalone"`, chạy bằng `node server.js`.
- **Thứ tự:** db khoẻ → migrate thoát 0 → api khoẻ → web khoẻ → nginx.
- **TLS:** certbot (webroot) gia hạn chứng chỉ mỗi 12 giờ; nginx reload mỗi 6 giờ. Chứng chỉ đầu tiên
  cấp một lần bằng `make cert-init` (ADR-0004).
- **Sao lưu và DR:** `pg_dump` hằng ngày ra nơi lưu ngoài host, cộng thử khôi phục mỗi tháng (TASK;
  chưa thiết kế ở đây).

## Quyết định
- ADR-0001 Monorepo với một stack compose
- ADR-0002 Backend: modular monolith theo feature, chia layer trong từng feature
- ADR-0003 Frontend: Next.js BFF với thư mục theo feature
- ADR-0004 Container: image multi-stage, compose base/override/prod, Nginx TLS
- ADR-0006 Nhánh task merge vào develop qua CI, release vào main bằng tag và pull request

## Lộ trình chuyển đổi (thành TASK sau khi duyệt; mỗi bước nhỏ và giữ xanh)
1. **Stack gốc:** chuyển `backend/docker-compose.yml` lên gốc thành `compose.yaml` +
   `compose.override.yaml`; thêm `infra/env/*.example`, `Makefile` và các dòng `.gitignore`.
2. **Image và luật backend:** `backend/Dockerfile`, `.dockerignore`; dev dependency `import-linter`
   + `.importlinter` (spike wildcard cho B4); trace id trong log.
3. **Frontend:** scaffold `frontend/` bằng fk-frontend/scaffold; đặt `output: "standalone"`; thêm
   `Dockerfile`, `.dockerignore`, `.dependency-cruiser.cjs`; `make types`.
4. **Stack prod:** `compose.prod.yaml`, `infra/nginx/`, certbot, kiểm D1, `make smoke` (TLS tự ký ở
   máy local).
5. **Kit:** đưa Dockerfile và config luật vào `fk-backend/scaffold`, `fk-frontend/scaffold` và một template
   compose để project mới có sẵn; thêm test cho kit.
6. **Tài liệu:** viết mục *Conventions* trong AGENTS.md; cập nhật gate DOD-001 (đã làm ở bản nháp);
   chạy `check.py`.

## Rủi ro
| Rủi ro | Ảnh hưởng | Giảm thiểu |
|---|---|---|
| Một module platform mới bắt đầu import feature | vòng import, platform dính vào feature | ngoại lệ B3 chỉ cho `app.db.models -> app.features.*.models`; mọi import khác làm `lint-imports` fail |
| Một VM là điểm lỗi duy nhất | downtime khi host hỏng | sao lưu và runbook khôi phục; xem lại khi có yêu cầu về độ sẵn sàng (điều kiện đảo trong ADR-0004) |
| Gia hạn chứng chỉ lỗi mà không ai biết | site sập sau 90 ngày | certbot renew mỗi 12 giờ; smoke check ngày hết hạn; cảnh báo TBD |
| Image Next.js standalone thiếu `public/` hoặc `.next/static` | tài nguyên tĩnh hỏng ở prod | bước COPY tường minh + `make smoke` tải thử một tài nguyên tĩnh |

## Câu hỏi mở
1. TBD(tên miền và email cho Let's Encrypt; chỉ cần ở lần deploy đầu)
2. Đã giải quyết bởi CR-003: GitHub Actions.
