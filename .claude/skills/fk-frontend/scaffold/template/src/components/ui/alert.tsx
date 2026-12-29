import type { ReactNode } from "react";

export type AlertTone = "error" | "info" | "success";

interface AlertProps {
  readonly tone: AlertTone;
  readonly title?: string;
  readonly children: ReactNode;
  /** Shown small so support can find the request in backend logs. */
  readonly reference?: string;
}

/** Errors interrupt (role=alert); info and success are polite (role=status). */
export function Alert({ tone, title, children, reference }: AlertProps) {
  return (
    <div role={tone === "error" ? "alert" : "status"} className="alert" data-tone={tone}>
      {title ? <p className="alert-title">{title}</p> : null}
      <div>{children}</div>
      {reference ? <p className="alert-reference">{reference}</p> : null}
    </div>
  );
}
