"use client";

interface ProgressBarProps {
  current: number;
  total: number;
}

export default function ProgressBar({ current, total }: ProgressBarProps) {
  const pct = Math.min(100, Math.max(0, ((current + 1) / Math.max(total, 1)) * 100));

  return (
    <div
      className="fixed top-0 left-0 right-0 z-50 h-[3px] bg-[#1C1C1E]"
      role="progressbar"
      aria-valuemin={0}
      aria-valuemax={100}
      aria-valuenow={Math.round(pct)}
      aria-label={`Progresso do quiz: pergunta ${current + 1} de ${total}`}
    >
      <div
        className="h-full bg-[#0A84FF] transition-all duration-200 ease-out"
        style={{ width: `${pct}%` }}
      />
    </div>
  );
}
