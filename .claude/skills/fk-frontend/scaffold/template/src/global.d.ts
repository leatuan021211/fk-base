import type { LOCALES } from "@/i18n/config";
import type messages from "@/messages/en.json";

/** Typed translation keys: a missing or misspelt key fails `npm run typecheck`. */
declare module "next-intl" {
  interface AppConfig {
    Locale: (typeof LOCALES)[number];
    Messages: typeof messages;
  }
}
