import { vi } from "vitest";

import { render, screen } from "@testing-library/react";

const status = vi.hoisted(() => ({ pending: false }));
vi.mock("react-dom", async (original) => ({
  ...(await original<typeof import("react-dom")>()),
  useFormStatus: () => status,
}));

const { SubmitButton } = await import("@/components/ui/submit-button");

describe("SubmitButton", () => {
  it("should be enabled with its label when idle", () => {
    status.pending = false;
    render(<SubmitButton label="Save" pendingLabel="Saving…" />);
    expect(screen.getByRole("button", { name: "Save" })).toBeEnabled();
  });

  it("should expose the full name when a repeated label needs context", () => {
    status.pending = false;
    render(<SubmitButton label="Delete" pendingLabel="Deleting…" accessibleLabel="Delete Tea" />);
    expect(screen.getByRole("button", { name: "Delete Tea" })).toHaveTextContent("Delete");
  });

  it("should be disabled and busy when the form is pending", () => {
    status.pending = true;
    render(<SubmitButton label="Save" pendingLabel="Saving…" variant="danger" />);
    const button = screen.getByRole("button", { name: "Saving…" });
    expect(button).toBeDisabled();
    expect(button).toHaveAttribute("aria-busy", "true");
    expect(button).toHaveAttribute("data-variant", "danger");
  });
});
