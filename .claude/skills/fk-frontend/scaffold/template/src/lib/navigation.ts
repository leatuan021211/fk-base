import type messages from "@/messages/en.json";

/** Primary navigation. `labelKey` is a key under "nav" in src/messages/*.json. */
export interface NavItem {
  readonly href: string;
  readonly labelKey: Exclude<keyof (typeof messages)["nav"], "label">;
}

export const NAV_ITEMS: readonly NavItem[] = [
  { href: "/", labelKey: "home" },
  // [fk-next-screen] nav items
];
