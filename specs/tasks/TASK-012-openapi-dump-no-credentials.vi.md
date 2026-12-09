---
id: TASK-012
type: task
title: "Không có credential trong URL dump OpenAPI"
status: approved
version: 1
updated: 2026-12-09
lang: vi
source_version: 1
links: [SYS-001, DOD-001]
state: done
owner: backend-engineer
estimate: S
depends_on: [TASK-010]
parallel: false
---

# TASK-012 Không có credential trong URL dump OpenAPI

## Tóm tắt
URL database giả dùng để dựng tài liệu OpenAPI offline (api_types.sh, test generator) có user:password, bị secscan đánh HIGH và làm `make check` fail sau TASK-010. Giờ URL không còn credential.

## Tệp
- Modify: `infra/scripts/api_types.sh`, `tests/kit/test_generators.py`

## Định nghĩa hoàn thành
- [x] DOD-001 (mọi dòng áp dụng)
- [x] secscan → 0 high
- [x] `make check` → exit 0

## Bằng chứng (2026-12-09)
- secscan trước → HIGH `scripts/api_types.sh:18 secrets/url-password`; sau → 0 high; `make check` → exit 0
- Người dùng duyệt (sau khi làm, xem TASK-014): 2026-12-09
