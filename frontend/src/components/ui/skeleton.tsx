interface SkeletonProps {
  /** Rows to reserve, so the real content does not shift the layout (CLS). */
  readonly rows?: number;
  readonly label: string;
}

export function Skeleton({ rows = 3, label }: SkeletonProps) {
  return (
    <div role="status" aria-live="polite" className="skeleton">
      <span className="sr-only">{label}</span>
      {Array.from({ length: rows }, (_, index) => (
        <div key={index} className="skeleton-row" aria-hidden="true" />
      ))}
    </div>
  );
}
