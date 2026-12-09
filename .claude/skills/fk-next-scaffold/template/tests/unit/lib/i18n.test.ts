import { DEFAULT_LOCALE, isLocale, negotiateLocale } from "@/i18n/config";
import en from "@/messages/en.json";
import vi from "@/messages/vi.json";

function keys(value: unknown, prefix = ""): string[] {
  if (typeof value !== "object" || value === null) return [prefix];
  return Object.entries(value).flatMap(([key, child]) =>
    keys(child, prefix ? `${prefix}.${key}` : key),
  );
}

function placeholders(text: string): string[] {
  return [...text.matchAll(/\{(\w+)\}/g)].map((match) => match[1] ?? "").sort();
}

describe("negotiateLocale", () => {
  it.each([
    [null, DEFAULT_LOCALE],
    ["", DEFAULT_LOCALE],
    ["en-US,en;q=0.9", "en"],
    ["fr-FR, vi;q=0.5, en;q=0.4", "vi"],
    ["en;q=0, vi;q=0.1", "vi"],
    ["de, fr", DEFAULT_LOCALE],
    ["en;q=abc", DEFAULT_LOCALE],
  ])("should pick %s -> %s when negotiating", (header, expected) => {
    expect(negotiateLocale(header)).toBe(expected);
  });

  it("should keep header order when qualities are equal", () => {
    expect(negotiateLocale("en, vi")).toBe("en");
  });
});

describe("isLocale", () => {
  it.each([
    ["vi", true],
    ["en", true],
    ["fr", false],
    [undefined, false],
    [null, false],
  ])("should return %s -> %s when checking support", (value, expected) => {
    expect(isLocale(value)).toBe(expected);
  });
});

describe("message catalogues", () => {
  it("should define the same keys in every language when catalogues are compared", () => {
    expect(keys(vi).sort()).toEqual(keys(en).sort());
  });

  it("should use the same placeholders in every language when a message has variables", () => {
    const flatVi = new Map(
      keys(vi).map((key) => [
        key,
        key.split(".").reduce<unknown>((node, part) => (node as Record<string, unknown>)[part], vi),
      ]),
    );
    for (const key of keys(en)) {
      const english = key
        .split(".")
        .reduce<unknown>((node, part) => (node as Record<string, unknown>)[part], en);
      expect({ key, vars: placeholders(String(flatVi.get(key))) }).toEqual({
        key,
        vars: placeholders(String(english)),
      });
    }
  });
});
