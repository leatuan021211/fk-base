import Link from "next/link";
import { useTranslations } from "next-intl";

import { NAV_ITEMS } from "@/lib/navigation";

import { LocaleSwitcher } from "./locale-switcher";

export function SiteHeader() {
  const t = useTranslations();
  return (
    <header className="site-header">
      <Link href="/" className="brand">
        {t("app.name")}
      </Link>
      <nav aria-label={t("nav.label")}>
        <ul>
          {NAV_ITEMS.map((item) => (
            <li key={item.href}>
              <Link href={item.href}>{t(`nav.${item.labelKey}`)}</Link>
            </li>
          ))}
        </ul>
      </nav>
      <LocaleSwitcher />
    </header>
  );
}
