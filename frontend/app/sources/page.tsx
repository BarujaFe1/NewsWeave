"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import { getProfile, getSources, updateProfile } from "@/lib/api";
import { ALL_CATEGORIES, CATEGORY_LABELS, CategoryId } from "@/lib/profile";
import { ArrowLeft, Check, Radio } from "lucide-react";

export default function SourcesPage() {
  const router = useRouter();
  const [enabled, setEnabled] = useState<string[]>([...ALL_CATEGORIES]);
  const [feedCounts, setFeedCounts] = useState<Record<string, number>>({});
  const [saving, setSaving] = useState(false);
  const [saved, setSaved] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const userId = localStorage.getItem("newsweave_user_id");
    if (!userId) {
      router.replace("/");
      return;
    }
    const t = setTimeout(async () => {
      try {
        const [profile, sources] = await Promise.all([
          getProfile(Number(userId)),
          getSources(),
        ]);
        setEnabled(
          profile.enabled_categories?.length
            ? profile.enabled_categories
            : [...ALL_CATEGORIES]
        );
        const counts: Record<string, number> = {};
        for (const cat of sources.categories) {
          counts[cat.id] = cat.feed_count;
        }
        setFeedCounts(counts);
      } catch {
        setError("Não foi possível carregar as fontes.");
      } finally {
        setLoading(false);
      }
    }, 0);
    return () => clearTimeout(t);
  }, [router]);

  function toggle(cat: string) {
    setSaved(false);
    setEnabled((prev) => {
      if (prev.includes(cat)) {
        if (prev.length === 1) return prev;
        return prev.filter((c) => c !== cat);
      }
      return [...prev, cat];
    });
  }

  async function handleSave() {
    const userId = localStorage.getItem("newsweave_user_id");
    if (!userId) return;
    setSaving(true);
    setError(null);
    try {
      await updateProfile(Number(userId), { enabled_categories: enabled });
      setSaved(true);
    } catch {
      setError("Erro ao salvar. Tente novamente.");
    } finally {
      setSaving(false);
    }
  }

  if (loading) {
    return (
      <div className="min-h-screen bg-[#0A0A0A] flex items-center justify-center px-6">
        <div className="text-center">
          <div className="w-8 h-8 border-2 border-[#0A84FF] border-t-transparent rounded-full animate-spin mx-auto mb-4" />
          <p className="text-sm text-[#A0A0A0]">Carregando fontes...</p>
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
            <Radio className="w-5 h-5 text-[#0A84FF]" /> Fontes
          </h1>
        </div>

        <p className="text-sm text-[#A0A0A0] mb-6">
          Escolha quais categorias entram no seu briefing. Pelo menos uma deve ficar ativa.
        </p>

        {error && <p className="text-sm text-[#FF453A] mb-4">{error}</p>}

        <ul className="space-y-2 mb-8">
          {ALL_CATEGORIES.map((cat) => {
            const on = enabled.includes(cat);
            return (
              <li key={cat}>
                <button
                  onClick={() => toggle(cat)}
                  className="w-full flex items-center justify-between rounded-2xl px-4 py-3 text-left transition-colors"
                  style={{
                    background: on ? "rgba(10,132,255,0.12)" : "rgba(255,255,255,0.04)",
                    border: on
                      ? "1px solid rgba(10,132,255,0.35)"
                      : "1px solid rgba(255,255,255,0.08)",
                  }}
                >
                  <div>
                    <p className="text-sm font-medium text-[#F5F5F5]">
                      {CATEGORY_LABELS[cat as CategoryId]}
                    </p>
                    <p className="text-xs text-[#666]">
                      {feedCounts[cat] ?? 0} feed{(feedCounts[cat] ?? 0) === 1 ? "" : "s"} RSS
                    </p>
                  </div>
                  <span
                    className="w-6 h-6 rounded-full flex items-center justify-center"
                    style={{
                      background: on ? "#0A84FF" : "rgba(255,255,255,0.08)",
                    }}
                  >
                    {on && <Check className="w-3.5 h-3.5 text-white" />}
                  </span>
                </button>
              </li>
            );
          })}
        </ul>

        <button
          onClick={handleSave}
          disabled={saving}
          className="w-full py-3 rounded-2xl text-sm font-semibold disabled:opacity-40"
          style={{ background: "#0A84FF", color: "#fff" }}
        >
          {saving ? "Salvando..." : saved ? "Salvo ✓" : "Salvar preferências"}
        </button>
        <p className="text-xs text-[#666] text-center mt-3">
          Ao salvar, o briefing de hoje é regenerado com as categorias ativas.
        </p>
      </div>
    </div>
  );
}
