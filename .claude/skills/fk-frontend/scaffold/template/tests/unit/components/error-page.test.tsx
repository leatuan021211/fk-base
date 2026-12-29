import { screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { vi } from "vitest";

import ErrorPage from "@/app/error";

import { renderWithIntl } from "../../support/render";

describe("ErrorPage", () => {
  it("should fetch the segment again when the retry button is pressed", async () => {
    // Next passes both: `reset` re-renders the payload that already failed, `retry` fetches a new one.
    const props = { error: new Error("boom"), retry: vi.fn(), reset: vi.fn() };
    renderWithIntl(<ErrorPage {...props} />);
    await userEvent.click(screen.getByRole("button", { name: "Try again" }));
    expect(props.retry).toHaveBeenCalledOnce();
    expect(props.reset).not.toHaveBeenCalled();
  });

  it("should show the reference but not the message when the error has a digest", () => {
    renderWithIntl(
      <ErrorPage
        error={Object.assign(new Error("secret detail"), { digest: "d1" })}
        retry={vi.fn()}
      />,
    );
    expect(screen.getByRole("alert")).toHaveTextContent("d1");
    expect(screen.queryByText(/secret detail/)).not.toBeInTheDocument();
  });
});
