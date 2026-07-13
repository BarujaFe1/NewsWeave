"use client";

import { useCallback, useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { getPipelineHealth, triggerIngest } from "@/lib/api";
import { Activity, ArrowLeft, RefreshCw } from "lucide-react";

type PipelineHealth = Awaited<ReturnType<typeof getPipelineHealth>>;

function statusColor(status: string): string {
  if (status === "ok") return "#30D158";
  if (status === "partial") return "#FF9F0A";
  if (status === "degraded") return "#FF453A";
  return "#A0A0A0";
}

export default function PipelinePage() {
  const router = useRouter();
  const [data, setData] = useState<PipelineHealth | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [ingesting, setIngesting] = useState(false);

  const load = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const health = await getPipelineHealth();
      setData(health);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Falha ao carregar pipeline");
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    const t = setTimeout(() => {
      void load();
    }, 0);
    return () => clearTimeout(t);
  }, [load]);

  async function handleIngest() {
    setIngesting(true);
    setError(null);
    try {
      await triggerIngest();
      await load();
    } catch (err) {
      setError(err instanceof Error ? err.message : "Falha na ingestão");
    } finally {
      setIngesting(false);
    }
  }

  if (loading && !data) {
    return (
      <div className="min-h-screen bg-[#0A0A0A] flex items-center justify-center px-6">
        <div className="text-center">
          <div className="w-8 h-8 border-2 border-[#0A84FF] border-t-transparent rounded-full animate-spin mx-auto mb-4" />
          <p className="text-sm text-[#A0A0A0]">Carregando saúde do pipeline...</p>
        </div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-[#0A0A0A]">
      <div className="max-w-2xl mx-auto px-4 py-8">
        <div className="flex items-center justify-between mb-8">
          <button
            onClick={() => router.push("/briefing")}
            className="inline-flex items-center gap-2 text-sm text-[#A0A0A0] hover:text-[#F5F5F5]"
            aria-label="Voltar ao briefing"
          >
            <ArrowLeft className="w-4 h-4" /> Briefing
          </button>
          <h1 className="text-xl font-semibold text-[#F5F5F5] inline-flex items-center gap-2">
            <Activity className="w-5 h-5 text-[#0A84FF]" /> Pipeline
          </h1>
        </div>

        <p className="text-sm text-[#A0A0A0] mb-6 leading-relaxed">
          Observabilidade da ingestão RSS: última corrida, feeds ok/falha, volume de artigos por
          categoria e motor de banco. Esta tela mostra o NewsWeave como <strong className="text-[#F5F5F5] font-medium">pipeline de dados</strong>, não só como agregador.
        </p>

        {error && (
          <p className="text-sm text-[#FF453A] mb-4" role="alert">
            {error}
          </p>
        )}

        {data && (
          <>
            <div
              className="rounded-2xl p-5 mb-4"
              style={{
                background: "rgba(255,255,255,0.04)",
                border: "1px solid rgba(255,255,255,0.08)",
              }}
            >
              <div className="flex items-center justify-between mb-3">
                <span className="text-xs uppercase tracking-wide text-[#666]">Status</span>
                <span
                  className="text-sm font-semibold uppercase"
                  style={{ color: statusColor(data.status) }}
                >
                  {data.status}
                </span>
              </div>
              <div className="grid grid-cols-2 gap-3 text-sm">
                <div>
                  <p className="text-[#666] text-xs mb-1">Banco</p>
                  <p className="text-[#F5F5F5] font-medium">{data.db}</p>
                </div>
                <div>
                  <p className="text-[#666] text-xs mb-1">Feeds no catálogo</p>
                  <p className="text-[#F5F5F5] font-medium">{data.catalog.feed_count}</p>
                </div>
                <div>
                  <p className="text-[#666] text-xs mb-1">Artigos</p>
                  <p className="text-[#F5F5F5] font-medium">{data.articles.total}</p>
                </div>
                <div>
                  <p className="text-[#666] text-xs mb-1">Briefings</p>
                  <p className="text-[#F5F5F5] font-medium">{data.briefings}</p>
                </div>
              </div>
            </div>

            <div
              className="rounded-2xl p-5 mb-4"
              style={{
                background: "rgba(255,255,255,0.04)",
                border: "1px solid rgba(255,255,255,0.08)",
              }}
            >
              <h2 className="text-sm font-semibold text-[#F5F5F5] mb-3">Última ingestão</h2>
              {!data.last_ingest ? (
                <p className="text-sm text-[#666]">
                  Nenhuma corrida registrada ainda. Rode “Atualizar notícias” ou o botão abaixo.
                </p>
              ) : (
                <div className="space-y-2 text-sm">
                  <p className="text-[#A0A0A0]">
                    +{data.last_ingest.articles_added} artigos · {data.last_ingest.feeds_ok}/
                    {data.last_ingest.feeds_total} feeds ok · {data.last_ingest.duration_ms} ms
                  </p>
                  <p className="text-xs text-[#666]">
                    {data.last_ingest.finished_at
                      ? new Date(data.last_ingest.finished_at).toLocaleString("pt-BR")
                      : "—"}
                    {data.last_ingest.success_rate != null
                      ? ` · taxa ${(data.last_ingest.success_rate * 100).toFixed(0)}%`
                      : ""}
                  </p>
                  {data.last_ingest.feeds_failed_count > 0 && (
                    <div className="mt-3">
                      <p className="text-xs text-[#FF9F0A] mb-2">
                        Falhas ({data.last_ingest.feeds_failed_count})
                      </p>
                      <ul className="space-y-1.5">
                        {data.last_ingest.feeds_failed.slice(0, 5).map((f) => (
                          <li key={f.url} className="text-xs text-[#A0A0A0] break-all">
                            <span className="text-[#666]">{f.category}</span> — {f.error}
                          </li>
                        ))}
                      </ul>
                    </div>
                  )}
                </div>
              )}
            </div>

            <div
              className="rounded-2xl p-5 mb-6"
              style={{
                background: "rgba(255,255,255,0.04)",
                border: "1px solid rgba(255,255,255,0.08)",
              }}
            >
              <h2 className="text-sm font-semibold text-[#F5F5F5] mb-3">Artigos por categoria</h2>
              {Object.keys(data.articles.by_category).length === 0 ? (
                <p className="text-sm text-[#666]">Sem artigos no banco.</p>
              ) : (
                <ul className="space-y-2">
                  {Object.entries(data.articles.by_category)
                    .sort((a, b) => b[1] - a[1])
                    .map(([cat, n]) => (
                      <li key={cat} className="flex justify-between text-sm">
                        <span className="text-[#A0A0A0]">{cat}</span>
                        <span className="text-[#F5F5F5] font-medium">{n}</span>
                      </li>
                    ))}
                </ul>
              )}
            </div>
          </>
        )}

        <button
          onClick={handleIngest}
          disabled={ingesting}
          className="w-full inline-flex items-center justify-center gap-2 py-3 rounded-2xl text-sm font-semibold disabled:opacity-40"
          style={{ background: "#0A84FF", color: "#fff" }}
        >
          <RefreshCw className={`w-4 h-4 ${ingesting ? "animate-spin" : ""}`} />
          {ingesting ? "Ingerindo RSS..." : "Rodar ingestão agora"}
        </button>
        <p className="text-xs text-[#666] text-center mt-3">
          Há cooldown de ~20s entre ingestões para proteger os feeds de origem.
        </p>
      </div>
    </div>
  );
}
