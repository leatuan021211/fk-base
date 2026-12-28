import { render, type RenderOptions } from "@testing-library/react";
import { NextIntlClientProvider } from "next-intl";
import type { ReactElement } from "react";

import { DEFAULT_TIME_ZONE } from "@/lib/constants";
import en from "@/messages/en.json";
import vi from "@/messages/vi.json";

const MESSAGES = { en, vi } as const;

/** Render inside the i18n provider, the way the app does. */
export function renderWithIntl(
  ui: ReactElement,
  locale: keyof typeof MESSAGES = "en",
  options?: RenderOptions,
) {
  return render(
    <NextIntlClientProvider
      locale={locale}
      messages={MESSAGES[locale]}
      timeZone={DEFAULT_TIME_ZONE}
    >
      {ui}
    </NextIntlClientProvider>,
    options,
  );
}
