"use client";

import { useEffect, useState } from "react";

import {
  api,
  ApiError,
  ASSET_CLASS_LABELS,
  groupByAssetClass,
  type DataProvider,
  type Health,
  type Instrument,
} from "@/lib/api";

type Load<T> = { state: "loading" } | { state: "ok"; data: T } | { state: "error"; message: string };

function useApi<T>(loader: () => Promise<T>): Load<T> {
  const [value, setValue] = useState<Load<T>>({ state: "loading" });
  useEffect(() => {
    let alive = true;
    loader()
      .then((data) => alive && setValue({ state: "ok", data }))
      .catch((e: unknown) =>
        alive &&
        setValue({ state: "error", message: e instanceof ApiError ? e.message : "Erreur inconnue" }),
      );
    return () => {
      alive = false;
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);
  return value;
}

function StatusDot({ ok }: { ok: boolean | null }) {
  const color = ok === null ? "bg-zinc-500" : ok ? "bg-emerald-400" : "bg-rose-500";
  return <span className={`inline-block h-2 w-2 rounded-full ${color}`} aria-hidden />;
}

export function SystemStatus({ health }: { health: Load<Health> }) {
  const apiOk = health.state === "loading" ? null : health.state === "ok";
  const dbOk = health.state === "ok" ? health.data.database === "ok" : apiOk === null ? null : false;
  return (
    <div className="flex flex-wrap items-center gap-x-5 gap-y-1 font-mono text-xs text-zinc-400">
      <span className="flex items-center gap-2" data-testid="api-status">
        <StatusDot ok={apiOk} /> API {apiOk === null ? "…" : apiOk ? "en ligne" : "injoignable"}
      </span>
      <span className="flex items-center gap-2" data-testid="db-status">
        <StatusDot ok={dbOk} /> Base {dbOk === null ? "…" : dbOk ? "connectée" : "indisponible"}
      </span>
      {health.state === "ok" && (
        <span>
          v{health.data.version} · {health.data.environment}
        </span>
      )}
    </div>
  );
}

export function InstrumentTable({ instruments }: { instruments: Instrument[] }) {
  return (
    <div className="divide-y divide-zinc-800/80">
      {groupByAssetClass(instruments).map(([code, list]) => (
        <section key={code} className="py-4 first:pt-0">
          <h3 className="mb-2 text-[11px] font-semibold uppercase tracking-[0.18em] text-zinc-500">
            {ASSET_CLASS_LABELS[code]}
          </h3>
          <table className="w-full table-fixed text-sm">
            <thead className="sr-only">
              <tr>
                <th>Symbole</th>
                <th>Instrument</th>
                <th>Prix</th>
                <th>Biais</th>
              </tr>
            </thead>
            <tbody>
              {list.map((i) => (
                <tr key={i.symbol} className="h-9">
                  <td className="w-20 font-mono font-medium text-zinc-100 sm:w-28">{i.symbol}</td>
                  <td className="truncate text-zinc-400" title={i.name}>
                    {i.name}
                  </td>
                  {/* Aucune donnée de marché avant le LOT 2 : on l'indique, on n'invente rien. */}
                  <td className="w-10 text-right font-mono text-zinc-600 sm:w-24" title="Données de marché : LOT 2">
                    —
                  </td>
                  <td className="w-10 text-right font-mono text-zinc-600 sm:w-24" title="Biais : LOT 5">
                    —
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </section>
      ))}
    </div>
  );
}

const PROVIDER_STATUS: Record<DataProvider["status"], string> = {
  candidate: "à l'étude",
  active: "actif",
  disabled: "désactivé",
};

const ROADMAP = [
  { lot: "LOT 1", label: "Fondations techniques", done: true },
  { lot: "LOT 2", label: "Données de marché", done: false },
  { lot: "LOT 3", label: "Interface graphique", done: false },
  { lot: "LOT 4", label: "Structure & liquidité", done: false },
  { lot: "LOT 5", label: "Narrative Engine", done: false },
  { lot: "LOT 6", label: "Moteur CRT", done: false },
  { lot: "LOT 7", label: "Signaux", done: false },
  { lot: "LOT 8", label: "Backtesting", done: false },
];

export default function Dashboard() {
  const health = useApi(() => api.health());
  const instruments = useApi(() => api.instruments());
  const providers = useApi(() => api.dataProviders());

  return (
    <div className="mx-auto w-full max-w-6xl px-5 py-8 sm:px-8">
      <header className="mb-10 flex flex-col gap-4 border-b border-zinc-800 pb-6 sm:flex-row sm:items-end sm:justify-between">
        <div>
          <p className="font-mono text-[11px] uppercase tracking-[0.3em] text-amber-400/90">
            Qytrex Analytics
          </p>
          <h1 className="mt-2 text-2xl font-semibold tracking-tight text-zinc-50 sm:text-3xl">
            Contexte · Liquidité · Narrative
          </h1>
        </div>
        <SystemStatus health={health} />
      </header>

      <div className="grid gap-10 lg:grid-cols-[1fr_300px]">
        <section aria-labelledby="instruments-title">
          <div className="mb-4 flex items-baseline justify-between">
            <h2 id="instruments-title" className="text-sm font-medium text-zinc-300">
              Instruments suivis
            </h2>
            <span className="font-mono text-[11px] text-zinc-600">prix et biais : à venir</span>
          </div>
          {instruments.state === "loading" && <p className="text-sm text-zinc-500">Chargement…</p>}
          {instruments.state === "error" && (
            <p role="alert" className="text-sm text-rose-400">
              Impossible de charger les instruments ({instruments.message}).
            </p>
          )}
          {instruments.state === "ok" && <InstrumentTable instruments={instruments.data} />}
        </section>

        <aside className="space-y-10 text-sm">
          <section>
            <h2 className="mb-3 text-sm font-medium text-zinc-300">Fournisseurs de données</h2>
            {providers.state === "ok" ? (
              <ul className="space-y-2">
                {providers.data.map((p) => (
                  <li key={p.code} className="flex justify-between gap-3">
                    <span className="text-zinc-300">{p.name}</span>
                    <span className="font-mono text-xs text-zinc-500">{PROVIDER_STATUS[p.status]}</span>
                  </li>
                ))}
              </ul>
            ) : (
              <p className="text-zinc-500">{providers.state === "loading" ? "Chargement…" : "Indisponible"}</p>
            )}
          </section>

          <section>
            <h2 className="mb-3 text-sm font-medium text-zinc-300">Avancement</h2>
            <ol className="space-y-1.5 font-mono text-xs">
              {ROADMAP.map((r) => (
                <li key={r.lot} className={r.done ? "text-emerald-400" : "text-zinc-600"}>
                  {r.done ? "■" : "□"} {r.lot} <span className="text-zinc-500">· {r.label}</span>
                </li>
              ))}
            </ol>
          </section>
        </aside>
      </div>
    </div>
  );
}
