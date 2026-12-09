"use client";

import { useTranslations } from "next-intl";

import { Alert } from "@/components/ui/alert";

/** Unexpected errors only: expected backend errors are shown inline by forms and pages. */
export default function ErrorPage({
  error,
  reset,
}: {
  readonly error: Error & { digest?: string };
  readonly reset: () => void;
}) {
  const t = useTranslations("errors");
  return (
    <Alert
      tone="error"
      title={t("pageTitle")}
      reference={error.digest ? t("reference", { id: error.digest }) : undefined}
    >
      <p>{t("pageBody")}</p>
      <button type="button" className="button" onClick={reset}>
        {t("retry")}
      </button>
    </Alert>
  );
}
