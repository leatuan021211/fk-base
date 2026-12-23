import { ApiError, fieldErrorMap } from "@/lib/api/errors";

/** State shared by every form Server Action (used with React's useActionState). */
export interface FormState {
  readonly status: "idle" | "success" | "error";
  readonly message?: string;
  readonly traceId?: string;
  readonly fieldErrors: Readonly<Record<string, string>>;
  readonly values: Readonly<Record<string, string>>;
}

export const INITIAL_FORM_STATE: FormState = { status: "idle", fieldErrors: {}, values: {} };

/** Text values of the named fields, kept so the form can be re-filled after an error. */
export function readValues(formData: FormData, names: readonly string[]): Record<string, string> {
  const values: Record<string, string> = {};
  for (const name of names) {
    const value = formData.get(name);
    if (typeof value === "string") values[name] = value;
  }
  return values;
}

/**
 * Backend errors become form state (message + per-field errors); anything else is re-thrown to error.tsx.
 * `fieldForCode` puts a business error next to the field it is about (e.g. NAME_TAKEN -> "name").
 */
export function toErrorState(
  error: unknown,
  values: Record<string, string>,
  fieldForCode: Readonly<Record<string, string>> = {},
): FormState {
  if (!(error instanceof ApiError)) throw error;
  const fieldErrors = fieldErrorMap(error.problem.errors);
  const field = fieldForCode[error.code];
  if (field) fieldErrors[field] ??= error.problem.detail;
  return {
    status: "error",
    message: error.problem.detail,
    traceId: error.problem.traceId,
    fieldErrors,
    values,
  };
}
