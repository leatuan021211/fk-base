import { render, screen } from "@testing-library/react";

import { Alert } from "@/components/ui/alert";
import { EmptyState } from "@/components/ui/empty-state";
import { Field } from "@/components/ui/field";
import { Pagination } from "@/components/ui/pagination";
import { Skeleton } from "@/components/ui/skeleton";

const LABELS = { nav: "Pagination", previous: "Previous", next: "Next", status: "Page 2 of 3" };

describe("Field", () => {
  it("should link label, hint and error when the field is invalid", () => {
    render(
      <Field name="name" label="Name" hint="Up to 120 characters" error="Too long" required />,
    );
    const input = screen.getByLabelText(/Name/);
    expect(input).toHaveAttribute("aria-invalid", "true");
    expect(input).toHaveAccessibleDescription("Up to 120 characters Too long");
    expect(input).toBeRequired();
  });

  it("should not mark the input invalid when there is no error", () => {
    render(<Field name="name" label="Name" />);
    expect(screen.getByLabelText("Name")).not.toHaveAttribute("aria-invalid");
    expect(screen.getByLabelText("Name")).not.toHaveAttribute("aria-describedby");
  });
});

describe("Alert", () => {
  it.each([
    ["error", "alert"],
    ["info", "status"],
    ["success", "status"],
  ] as const)("should use role %s -> %s when rendering a tone", (tone, role) => {
    render(
      <Alert tone={tone} title="Title" reference="Ref 1">
        Body
      </Alert>,
    );
    expect(screen.getByRole(role)).toHaveTextContent("TitleBodyRef 1");
  });

  it("should render only the body when title and reference are absent", () => {
    render(<Alert tone="info">Only body</Alert>);
    expect(screen.getByRole("status")).toHaveTextContent(/^Only body$/);
  });
});

describe("Pagination", () => {
  it("should link previous and next when on a middle page", () => {
    render(<Pagination page={2} pages={3} basePath="/products" labels={LABELS} />);
    expect(screen.getByRole("link", { name: "Previous" })).toHaveAttribute("href", "/products");
    expect(screen.getByRole("link", { name: "Next" })).toHaveAttribute("href", "/products?page=3");
  });

  it("should hide previous on the first page and next on the last page", () => {
    const { rerender } = render(<Pagination page={1} pages={2} basePath="/p" labels={LABELS} />);
    expect(screen.queryByRole("link", { name: "Previous" })).toBeNull();
    rerender(<Pagination page={2} pages={2} basePath="/p" labels={LABELS} />);
    expect(screen.queryByRole("link", { name: "Next" })).toBeNull();
  });

  it("should render nothing when there is a single page", () => {
    const { container } = render(<Pagination page={1} pages={1} basePath="/p" labels={LABELS} />);
    expect(container).toBeEmptyDOMElement();
  });
});

describe("EmptyState and Skeleton", () => {
  it("should show title, description and action when empty", () => {
    render(
      <EmptyState
        title="No products"
        description="Create the first one"
        action={<a href="/new">New</a>}
      />,
    );
    expect(screen.getByRole("region", { name: "No products" })).toHaveTextContent(
      "Create the first one",
    );
  });

  it("should render only the title when description and action are absent", () => {
    render(<EmptyState title="Nothing" />);
    expect(screen.getByRole("region", { name: "Nothing" })).toHaveTextContent(/^Nothing$/);
  });

  it("should announce loading and reserve rows when loading", () => {
    const { container } = render(<Skeleton rows={2} label="Loading" />);
    expect(screen.getByRole("status")).toHaveTextContent("Loading");
    expect(container.querySelectorAll(".skeleton-row")).toHaveLength(2);
  });
});
