import Link from "next/link";

import { FIRST_PAGE } from "@/lib/constants";

interface PaginationProps {
  readonly page: number;
  readonly pages: number;
  readonly basePath: string;
  readonly labels: {
    readonly nav: string;
    readonly previous: string;
    readonly next: string;
    readonly status: string;
  };
}

function hrefFor(basePath: string, page: number): string {
  return page === FIRST_PAGE ? basePath : `${basePath}?page=${page}`;
}

/** Link-based pagination: works without JS, keeps the page in the URL (shareable, back button). */
export function Pagination({ page, pages, basePath, labels }: PaginationProps) {
  if (pages <= FIRST_PAGE) return null;
  return (
    <nav aria-label={labels.nav} className="pagination">
      {page > FIRST_PAGE ? (
        <Link href={hrefFor(basePath, page - 1)} rel="prev">
          {labels.previous}
        </Link>
      ) : null}
      <span aria-current="page">{labels.status}</span>
      {page < pages ? (
        <Link href={hrefFor(basePath, page + 1)} rel="next">
          {labels.next}
        </Link>
      ) : null}
    </nav>
  );
}
