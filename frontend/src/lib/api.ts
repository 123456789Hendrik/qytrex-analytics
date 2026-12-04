/**
 * Client typé de l'API Qytrex. Aucune donnée n'est inventée côté frontend :
 * tout ce qui est affiché vient de l'API, et une erreur réseau est montrée comme telle.
 */

export const API_BASE_URL =
  process.env.NEXT_PUBLIC_API_URL?.replace(/\/$/, "") ?? "http://localhost:8000";

export type AssetClassCode = "FOREX" | "METAL" | "CRYPTO";

export interface Health {
  status: "ok" | "degraded";
  version: string;
  environment: string;
  database: "ok" | "unreachable";
}

export interface Instrument {
  symbol: string;
  name: string;
  asset_class: AssetClassCode;
  base_asset: string;
  quote_asset: string;
  is_active: boolean;
}

export interface DataProvider {
  code: string;
  name: string;
  status: "candidate" | "active" | "disabled";
  notes: string | null;
}

export class ApiError extends Error {
  constructor(
    message: string,
    public readonly status: number | null,
  ) {
    super(message);
    this.name = "ApiError";
  }
}

async function getJson<T>(path: string, fetchImpl: typeof fetch = fetch): Promise<T> {
  let res: Response;
  try {
    res = await fetchImpl(`${API_BASE_URL}/api/v1${path}`, { cache: "no-store" });
  } catch {
    throw new ApiError("API injoignable", null);
  }
  // /health renvoie 503 avec un corps exploitable quand la base est indisponible.
  if (!res.ok && !(path === "/health" && res.status === 503)) {
    throw new ApiError(`Erreur API ${res.status}`, res.status);
  }
  return (await res.json()) as T;
}

export const api = {
  health: (f?: typeof fetch) => getJson<Health>("/health", f),
  instruments: (f?: typeof fetch) => getJson<Instrument[]>("/instruments", f),
  dataProviders: (f?: typeof fetch) => getJson<DataProvider[]>("/data-providers", f),
};

export const ASSET_CLASS_LABELS: Record<AssetClassCode, string> = {
  FOREX: "Forex",
  METAL: "Métaux",
  CRYPTO: "Crypto",
};

export function groupByAssetClass(instruments: Instrument[]): [AssetClassCode, Instrument[]][] {
  const order: AssetClassCode[] = ["FOREX", "METAL", "CRYPTO"];
  return order
    .map((code) => [code, instruments.filter((i) => i.asset_class === code)] as [
      AssetClassCode,
      Instrument[],
    ])
    .filter(([, list]) => list.length > 0);
}
