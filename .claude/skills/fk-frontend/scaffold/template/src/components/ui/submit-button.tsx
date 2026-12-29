"use client";

import { useFormStatus } from "react-dom";

interface SubmitButtonProps {
  readonly label: string;
  readonly pendingLabel: string;
  readonly variant?: "primary" | "danger";
  /** Full name when the visible label repeats (e.g. "Delete" in every table row). Must contain the label. */
  readonly accessibleLabel?: string;
}

/** Disabled while the form's action runs, so a slow network cannot cause a double submit. */
export function SubmitButton({
  label,
  pendingLabel,
  variant = "primary",
  accessibleLabel,
}: SubmitButtonProps) {
  const { pending } = useFormStatus();
  return (
    <button
      type="submit"
      className="button"
      data-variant={variant}
      disabled={pending}
      aria-busy={pending}
      aria-label={pending ? undefined : accessibleLabel}
    >
      {pending ? pendingLabel : label}
    </button>
  );
}
