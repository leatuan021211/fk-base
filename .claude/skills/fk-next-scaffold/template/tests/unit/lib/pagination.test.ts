import { parsePage } from "@/lib/pagination";

describe("parsePage", () => {
  it.each([
    [undefined, 1],
    ["1", 1],
    ["7", 7],
    [["3", "9"], 3],
    ["0", 1],
    ["-2", 1],
    ["2.5", 1],
    ["abc", 1],
    ["", 1],
    ["99999999999999999999", 1],
  ])("should read %j as page %i when parsing the search param", (value, expected) => {
    expect(parsePage(value)).toBe(expected);
  });
});
