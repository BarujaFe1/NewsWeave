"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { getBriefingHistory, getBriefingById } from "@/lib/api";
import BriefingCard from "@/components/BriefingCard";
import TagBadge from "@/components/TagBadge";
import StoicQuote from "@/components/StoicQuote";
import { ArrowLeft, CalendarDays } from "lucide-react";

interface HistoryItem {
  id: number;
  date: string | null;
  top_count: number;
  preview_title: string | null;
  stoic_quote: string | null;
}

interface BriefingData {
  greeting: string;
  date: string;
  stoic_quote: string | null;
  top_15: {
    rank: number;
    title: string;
    link: string;
    summary: string;
    category: string;
    source: string;
    relevance_score: number;
  }[];
  radar: {
    title: string;
    link: string;
    category: string;
  }[];
}

export default function HistoryPage() {
  const router = useRouter();
  const [items, setItems] = useState<HistoryItem[]>([]);
  const [selected, setSelected] = useState<BriefingData | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const userId = localStorage.getItem("newsweave_user_id");
    if (!userId) {
      router.replace("/");
      return;
    }
    const t = setTimeout(async () => {
      try {
        const hist = await getBriefingHistory(Number(userId));
        setItems(hist);
      } catch {
        setError("Não foi possível carregar o histórico.");
      } finally {
        setLoading(false);
      }
    }, 0);
    return () => clearTimeout(t);
  }, [router]);

  async function openBriefing(id: number) {
    const userId = localStorage.getItem("newsweave_user_id");
    if (!userId) return;
    setLoading(true);
    setError(null);
    try {
      const data = await getBriefingById(Number(userId), id);
      setSelected(data);
    } catch {
      setError("Briefing não encontrado.");
    } finally {
      setLoading(false);
    }
  }

  if (loading && !selected && items.length === 0) {
    return (
      <div className="min-h-screen bg-[#0A0A0A] flex items-center justify-center px-6">
        <div className="text-center">
          <div className="w-8 h-8 border-2 border-[#0A84FF] border-t-transparent rounded-full animate-spin mx-auto mb-4" />
          <p className="text-sm text-[#A0A0A0]">Carregando histórico...</p>
        </div>
      </div>
    );
  }

  if (selected) {
    return (
      <div className="min-h-screen bg-[#0A0A0A]">
        <div className="max-w-2xl mx-auto px-4 py-8">
          <button
            onClick={() => setSelected(null)}
            className="inline-flex items-center gap-2 text-sm text-[#A0A0A0] hover:text-[#F5F5F5] mb-6"
          >
            <ArrowLeft className="w-4 h-4" /> Voltar ao histórico
          </button>
          <h1 className="text-2xl font-bold text-[#F5F5F5] mb-1">{selected.greeting}</h1>
          <p className="text-sm text-[#A0A0A0] mb-6">
            {new Date(selected.date).toLocaleDateString("pt-BR", {
              weekday: "long",
              day: "numeric",
              month: "long",
            })}
          </p>
          {selected.stoic_quote && (
            <div className="mb-8">
              <StoicQuote quote={selected.stoic_quote} />
            </div>
          )}
          <section className="mb-10 space-y-3">
            {selected.top_15.map((article) => (
              <BriefingCard
                key={`${article.rank}-${article.link}`}
                rank={article.rank}
                tags={[article.category || "outros"]}
                title={article.title}
                context={article.summary || ""}
                source={article.source || ""}
                link={article.link}
                relevanceScore={article.relevance_score}
              />
            ))}
          </section>
          <section>
            <h2 className="text-lg font-semibold text-[#F5F5F5] mb-4">Radar</h2>
            <ul className="space-y-2">
              {selected.radar.map((item, i) => (
                <li key={i} className="flex items-start gap-2 text-sm text-[#A0A0A0]">
                  <TagBadge label={item.category || "outros"} />
                  <a href={item.link} target="_blank" rel="noopener noreferrer" className="hover:text-[#F5F5F5]">
                    {item.title}
                  </a>
                </li>
              ))}
            </ul>
          </section>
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
          >
            <ArrowLeft className="w-4 h-4" /> Briefing
          </button>
          <h1 className="text-xl font-semibold text-[#F5F5F5] inline-flex items-center gap-2">
            <CalendarDays className="w-5 h-5 text-[#0A84FF]" /> Histórico
          </h1>
        </div>

        {error && <p className="text-sm text-[#FF453A] mb-4">{error}</p>}

        {items.length === 0 ? (
          <p className="text-sm text-[#A0A0A0]">Nenhum briefing salvo ainda. Gere o de hoje primeiro.</p>
        ) : (
          <ul className="space-y-3">
            {items.map((item) => (
              <li key={item.id}>
                <button
                  onClick={() => openBriefing(item.id)}
                  className="w-full text-left rounded-2xl p-4 transition-colors"
                  style={{
                    background: "rgba(255,255,255,0.04)",
                    border: "1px solid rgba(255,255,255,0.08)",
                  }}
                >
                  <div className="flex items-center justify-between gap-3 mb-1">
                    <span className="text-sm font-medium text-[#F5F5F5]">
                      {item.date
                        ? new Date(item.date).toLocaleDateString("pt-BR", {
                            weekday: "short",
                            day: "numeric",
                            month: "short",
                          })
                        : `Briefing #${item.id}`}
                    </span>
                    <span className="text-xs text-[#666]">{item.top_count} manchetes</span>
                  </div>
                  {item.preview_title && (
                    <p className="text-sm text-[#A0A0A0] line-clamp-2">{item.preview_title}</p>
                  )}
                </button>
              </li>
            ))}
          </ul>
        )}
      </div>
    </div>
  );
}
