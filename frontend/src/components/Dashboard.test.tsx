import { render, screen, within } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";

import Dashboard, { InstrumentTable, SystemStatus } from "./Dashboard";

afterEach(() => vi.unstubAllGlobals());

describe("SystemStatus", () => {
  it("affiche l'API injoignable en cas d'erreur", () => {
    render(<SystemStatus health={{ state: "error", message: "API injoignable" }} />);
    expect(screen.getByTestId("api-status")).toHaveTextContent("injoignable");
    expect(screen.getByTestId("db-status")).toHaveTextContent("indisponible");
  });
});

describe("InstrumentTable", () => {
  it("n'affiche aucun prix inventé", () => {
    render(
      <InstrumentTable
        instruments={[
          { symbol: "EURUSD", name: "Euro / Dollar", asset_class: "FOREX", base_asset: "EUR", quote_asset: "USD", is_active: true },
        ]}
      />,
    );
    const row = screen.getByText("EURUSD").closest("tr")!;
    expect(within(row).getAllByText("—")).toHaveLength(2);
  });
});

describe("Dashboard", () => {
  it("charge les instruments depuis l'API", async () => {
    const responses: Record<string, unknown> = {
      "/health": { status: "ok", version: "0.1.0", environment: "test", database: "ok" },
      "/instruments": [
        { symbol: "XAUUSD", name: "Or / Dollar", asset_class: "METAL", base_asset: "XAU", quote_asset: "USD", is_active: true },
      ],
      "/data-providers": [{ code: "twelve_data", name: "Twelve Data", status: "candidate", notes: null }],
    };
    vi.stubGlobal(
      "fetch",
      vi.fn(async (url: string) => {
        const path = url.split("/api/v1")[1];
        return new Response(JSON.stringify(responses[path]), { status: 200 });
      }),
    );
    render(<Dashboard />);
    expect(await screen.findByText("XAUUSD")).toBeInTheDocument();
    expect(await screen.findByText("Twelve Data")).toBeInTheDocument();
    expect(await screen.findByTestId("db-status")).toHaveTextContent("connectée");
  });
});
