---
id: TASK-009
type: task
title: "Test end-to-end với stack compose"
status: approved
version: 1
updated: 2026-12-09
lang: vi
source_version: 1
links: [SYS-001, DOD-001]
state: done
owner: frontend-engineer
estimate: M
depends_on: []
parallel: false
---

# TASK-009 Test end-to-end với stack compose

## Tóm tắt
`make e2e` build lại stack dev và chạy Playwright + axe (Chromium) với E2E_BACKEND=1; spec stack chứng minh đường BFF tới api và việc trả lại request id. Proxy web giờ kiểm X-Request-ID gửi vào theo luật của backend và trả nó về trong response (SYS-001 §Logging và tracing).

## Tệp
- Create: `frontend/tests/e2e/stack.spec.ts`, `frontend/src/lib/security/request-id.ts`, `frontend/tests/unit/lib/request-id.test.ts` (same in the fk-next-scaffold template)
- Modify: `frontend/src/proxy.ts` (+ template), `Makefile`

## Định nghĩa hoàn thành
- [x] DOD-001 (mọi dòng áp dụng)
- [x] `make e2e` → 6 passed (Chromium)
- [x] `npm run check` → 95 test pass
- [x] test generator Next của kit xanh

## Bằng chứng (2026-12-09)
- `make e2e` → 6 passed (Chromium); `npm run check` → 95 test pass; test generator Next của kit → 6 passed
- Trước khi sửa response của web không có x-request-id (curl không thấy)
- Người dùng duyệt (sau khi làm, xem TASK-014): 2026-12-09
