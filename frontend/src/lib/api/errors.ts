import { z } from "zod";

import { FIELD_LOCATION_PREFIXES } from "@/lib/constants";

/** Backend error body (RFC 9457 problem+json, fk-backend/errors contract). */
const FieldErrorSchema = z.object({ field: z.string(), code: z.string(), message: z.string() });
const ProblemSchema = z.object({
  status: z.number().int(),
  code: z.string(),
  title: z.string().optional(),
  detail: z.string(),
  trace_id: z.string().nullish(),
  errors: z.array(FieldErrorSchema).nullish(),
});

export type FieldError = z.infer<typeof FieldErrorSchema>;

export interface Problem {
  readonly status: number;
  readonly code: string;
  readonly detail: string;
  readonly traceId?: string;
  readonly errors: readonly FieldError[];
}

/** A failed backend call. `detail` and field messages are already in the user's language. */
export class ApiError extends Error {
  readonly problem: Problem;

  constructor(problem: Problem) {
    super(problem.detail);
    this.name = "ApiError";
    this.problem = problem;
  }

  get code(): string {
    return this.problem.code;
  }

  get status(): number {
    return this.problem.status;
  }
}

/** Read a problem body; anything else becomes an UNEXPECTED_RESPONSE-style problem with `fallback`. */
export function parseProblem(
  body: unknown,
  status: number,
  fallback: Omit<Problem, "status" | "errors">,
): Problem {
  const parsed = ProblemSchema.safeParse(body);
  if (!parsed.success) return { ...fallback, status, errors: [] };
  const { trace_id: traceId, errors, ...rest } = parsed.data;
  return {
    status: rest.status,
    code: rest.code,
    detail: rest.detail,
    traceId: traceId ?? undefined,
    errors: errors ?? [],
  };
}

/** "body.name" -> "name"; "body.items.0.qty" -> "items.0.qty". */
export function fieldName(field: string): string {
  const prefix = FIELD_LOCATION_PREFIXES.find((candidate) => field.startsWith(candidate));
  return prefix ? field.slice(prefix.length) : field;
}

/** First message per form field, keyed by the field's form name. */
export function fieldErrorMap(errors: readonly FieldError[]): Record<string, string> {
  const map: Record<string, string> = {};
  for (const error of errors) {
    const name = fieldName(error.field);
    map[name] ??= error.message;
  }
  return map;
}
