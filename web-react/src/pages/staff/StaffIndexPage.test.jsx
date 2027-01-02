// @vitest-environment jsdom
/**
 * A month the index has no total for is unknown, not empty: the page must
 * not turn it into a 0, which would read as "nobody watched".
 */
import { afterEach, describe, expect, it, vi } from "vitest";
import { cleanup, render, waitFor } from "@testing-library/react";

vi.mock("../../lib/api", () => ({ api: { get: vi.fn() } }));

import { api } from "../../lib/api";
import StaffIndexPage from "./StaffIndexPage";

afterEach(cleanup);

const mes = (mes, visualitzacions) => ({
  mes,
  setmanes: 4,
  setmanes_del_mes: 5,
  visualitzacions,
  cancons_mesurades: 11,
  cancons_noves: 12,
  artistes_debut: 13,
});

describe("StaffIndexPage", () => {
  it("shows an unknown total as a dash and a known one as its figure", async () => {
    api.get.mockResolvedValue({
      results: [mes("2026-11", 7654321), mes("2026-12", null)],
    });
    const { container } = render(<StaffIndexPage />);
    const files = () => [...container.querySelectorAll("tbody tr")];
    await waitFor(() => expect(files()).toHaveLength(2));

    const total = (fila) => fila.cells[2].textContent;
    const ambTotal = files().find((f) => total(f) !== "—");
    const senseTotal = files().find((f) => total(f) === "—");
    expect(total(ambTotal).replace(/\D/g, "")).toBe("7654321");
    expect(senseTotal).toBeDefined();
  });
});
