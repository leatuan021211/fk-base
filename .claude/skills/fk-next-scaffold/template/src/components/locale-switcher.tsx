import { useLocale, useTranslations } from "next-intl";

import { setLocale } from "@/i18n/actions";
import { LOCALES } from "@/i18n/config";

/** No client JS: each language is a submit button of a Server Action form. */
export function LocaleSwitcher() {
  const current = useLocale();
  const t = useTranslations("locale");
  return (
    <form action={setLocale} className="locale-switcher" aria-label={t("label")}>
      {LOCALES.map((locale) => (
        <button
          key={locale}
          type="submit"
          name="locale"
          value={locale}
          aria-pressed={locale === current}
          lang={locale}
        >
          {t(locale)}
        </button>
      ))}
    </form>
  );
}
