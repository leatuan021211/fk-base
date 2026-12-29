import { getTranslations } from "next-intl/server";
import { Suspense } from "react";

import { Alert } from "@/components/ui/alert";
import { Skeleton } from "@/components/ui/skeleton";
import { getApiStatus } from "@/lib/api/health";

async function ApiStatusLine() {
  const [status, t, tErrors] = await Promise.all([
    getApiStatus(),
    getTranslations("home"),
    getTranslations("errors"),
  ]);
  if (status.ok) return <Alert tone="success">{t("apiReady")}</Alert>;
  return (
    <Alert
      tone="error"
      title={t("apiDown")}
      reference={status.traceId ? tErrors("reference", { id: status.traceId }) : undefined}
    >
      {status.detail}
    </Alert>
  );
}

export default async function HomePage() {
  const t = await getTranslations("home");
  return (
    <>
      <h1>{t("title")}</h1>
      <p>{t("intro")}</p>
      <Suspense fallback={<Skeleton rows={1} label={t("checking")} />}>
        <ApiStatusLine />
      </Suspense>
    </>
  );
}
