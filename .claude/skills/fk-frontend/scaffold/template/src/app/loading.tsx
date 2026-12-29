import { useTranslations } from "next-intl";

import { Skeleton } from "@/components/ui/skeleton";

export default function Loading() {
  const t = useTranslations("common");
  return <Skeleton label={t("loading")} />;
}
