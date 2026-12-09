import { buildCsp, createNonce, isProtectedPath } from "@/lib/security/csp";

describe("buildCsp", () => {
  it("should allow only nonce scripts when running in production", () => {
    const policy = buildCsp("abc", false);
    expect(policy).toContain("script-src 'self' 'nonce-abc' 'strict-dynamic'");
    expect(policy).toContain("style-src 'self' 'nonce-abc'");
    expect(policy).toContain("frame-ancestors 'none'");
    expect(policy).toContain("object-src 'none'");
    expect(policy).toContain("upgrade-insecure-requests");
    expect(policy).not.toContain("unsafe-eval");
    expect(policy).not.toContain("unsafe-inline");
  });

  it("should relax eval and inline styles when running in development", () => {
    const policy = buildCsp("abc", true);
    expect(policy).toContain("'unsafe-eval'");
    expect(policy).toContain("style-src 'self' 'unsafe-inline'");
    expect(policy).not.toContain("upgrade-insecure-requests");
  });
});

describe("createNonce", () => {
  it("should return a different base64 value when called twice", () => {
    const first = createNonce();
    expect(first).toMatch(/^[A-Za-z0-9+/=]+$/);
    expect(createNonce()).not.toBe(first);
  });
});

describe("isProtectedPath", () => {
  it.each([
    ["/account", ["/account"], true],
    ["/account/orders", ["/account"], true],
    ["/accounting", ["/account"], false],
    ["/", ["/account"], false],
    ["/account", [], false],
  ])("should return %s in %j -> %s when matching prefixes", (path, prefixes, expected) => {
    expect(isProtectedPath(path, prefixes)).toBe(expected);
  });
});
