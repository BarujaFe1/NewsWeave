interface TagBadgeProps {
  label: string;
}

/** Keys match category ids from the API and human labels from CATEGORY_LABELS. */
const TAG_COLORS: Record<string, { text: string; border: string }> = {
  ECONOMIA: { text: "#30D158", border: "#30D15822" },
  "ECONOMIA & MERCADO": { text: "#30D158", border: "#30D15822" },
  MERCADO: { text: "#30D158", border: "#30D15822" },
  POLITICA: { text: "#FF453A", border: "#FF453A22" },
  TECH: { text: "#FF9F0A", border: "#FF9F0A22" },
  TECNOLOGIA: { text: "#FF9F0A", border: "#FF9F0A22" },
  GAMES: { text: "#64D2FF", border: "#64D2FF22" },
  ESPORTES: { text: "#0A84FF", border: "#0A84FF22" },
  MUNDO: { text: "#FF6961", border: "#FF696122" },
  SAUDE: { text: "#30D158", border: "#30D15822" },
  "LOCAL (SP)": { text: "#BF5AF2", border: "#BF5AF222" },
  LOCAL_SP: { text: "#BF5AF2", border: "#BF5AF222" },
  CRYPTO: { text: "#BF5AF2", border: "#BF5AF222" },
  TIMAO: { text: "#0A84FF", border: "#0A84FF22" },
  BASTIDORES: { text: "#0A84FF", border: "#0A84FF22" },
  CIENCIA: { text: "#FF9F0A", border: "#FF9F0A22" },
  OUTROS: { text: "#A0A0A0", border: "#A0A0A022" },
};

function normalize(label: string): string {
  return label
    .normalize("NFD")
    .replace(/[\u0300-\u036f]/g, "")
    .replace(/[_-]+/g, " ")
    .trim()
    .toUpperCase();
}

export default function TagBadge({ label }: TagBadgeProps) {
  const key = normalize(label);
  const colors = TAG_COLORS[key] ?? { text: "#A0A0A0", border: "#A0A0A022" };

  return (
    <span
      className="inline-flex items-center px-2.5 py-0.5 rounded-full text-[11px] font-medium leading-5 tracking-wide uppercase"
      style={{
        backgroundColor: "#1C1C1E",
        color: colors.text,
        border: `1px solid ${colors.border}`,
      }}
    >
      {label}
    </span>
  );
}
