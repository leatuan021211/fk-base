import type { ReactNode } from "react";

interface EmptyStateProps {
  readonly title: string;
  readonly description?: string;
  readonly action?: ReactNode;
}

export function EmptyState({ title, description, action }: EmptyStateProps) {
  return (
    <section className="empty-state" aria-label={title}>
      <p className="empty-state-title">{title}</p>
      {description ? <p>{description}</p> : null}
      {action}
    </section>
  );
}
