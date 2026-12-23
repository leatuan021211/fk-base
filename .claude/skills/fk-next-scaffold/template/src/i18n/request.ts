import { cookies, headers } from "next/headers";
import { getRequestConfig } from "next-intl/server";

import { ACCEPT_LANGUAGE_HEADER, DEFAULT_TIME_ZONE, LOCALE_COOKIE } from "@/lib/constants";

import { isLocale, negotiateLocale } from "./config";

export default getRequestConfig(async () => {
  const fromCookie = (await cookies()).get(LOCALE_COOKIE)?.value;
  const locale = isLocale(fromCookie)
    ? fromCookie
    : negotiateLocale((await headers()).get(ACCEPT_LANGUAGE_HEADER));
  return {
    locale,
    timeZone: DEFAULT_TIME_ZONE,
    messages: (await import(`../messages/${locale}.json`)).default,
  };
});
