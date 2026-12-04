import { describe, expect, it, vi } from "vitest";

import { api, ApiError, groupByAssetClass, type Instrument } from "./api";

const jsonResponse = (body: unknown, status = 200) =>
  new Response(JSON.stringify(body), { status, headers: { "Content-Type": "application/json" } });

const inst = (symbol: string, asset_class: Instrument["asset_class"]): Instrument => ({
  symbol,
  name: symbol,
  asset_class,
  base_asset: symbol.slice(0, 3),
  quote_asset: symbol.slice(3),
  is_active: true,
});

describe("api client", () => {
  it("appelle le bon endpoint versionné", async () => {
    const fetchMock = vi.fn().mockResolvedValue(jsonResponse([]));
    await api.instruments(fetchMock);
    expect(fetchMock.mock.calls[0][0]).toMatch(/\/api\/v1\/instruments$/);
  });

  it("lit le corps de /health même en 503 (base indisponible)", async () => {
    const body = { status: "degraded", version: "0.1.0", environment: "test", database: "unreachable" };
    const health = await api.health(vi.fn().mockResolvedValue(jsonResponse(body, 503)));
    expect(health.database).toBe("unreachable");
  });

  it("lève ApiError sur une erreur HTTP", async () => {
    await expect(api.instruments(vi.fn().mockResolvedValue(jsonResponse({}, 500)))).rejects.toThrow(
      ApiError,
    );
  });

  it("lève ApiError quand l'API est injoignable", async () => {
    const err = await api.health(vi.fn().mockRejectedValue(new TypeError("fail"))).catch((e) => e);
    expect(err).toBeInstanceOf(ApiError);
    expect(err.status).toBeNull();
  });
});

describe("groupByAssetClass", () => {
  it("regroupe dans l'ordre Forex, Métaux, Crypto et omet les groupes vides", () => {
    const groups = groupByAssetClass([inst("BTCUSD", "CRYPTO"), inst("EURUSD", "FOREX")]);
    expect(groups.map(([c]) => c)).toEqual(["FOREX", "CRYPTO"]);
  });
});
