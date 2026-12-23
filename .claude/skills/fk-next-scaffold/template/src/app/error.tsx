"use client";

import { useTranslations } from "next-intl";

import { Alert } from "@/components/ui/alert";

/**
 * Unexpected errors only: expected backend errors are shown inline by forms and pages.
 * `retry` fetches the segment again; `reset` would only re-render the same failed payload.
 */
export default function ErrorPage({
  error,
  retry,
}: {
  readonly error: Error & { digest?: string };
  readonly retry: () => void;
}) {
  const t = useTranslations("errors");
  return (
    <Alert
      tone="error"
      title={t("pageTitle")}
      reference={error.digest ? t("reference", { id: error.digest }) : undefined}
    >
      <p>{t("pageBody")}</p>
      <button type="button" className="button" onClick={retry}>
        {t("retry")}
      </button>
    </Alert>
  );
}
