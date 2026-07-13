import { UserProfile } from "./profile";

// Empty string = same-origin (Vercel rewrites /api/* to the FastAPI service).
// Locally, frontend/.env.local should set NEXT_PUBLIC_API_URL=http://localhost:8001.
const API_URL = (process.env.NEXT_PUBLIC_API_URL ?? "").replace(/\/$/, "");

function api(path: string): string {
  return `${API_URL}${path}`;
}

export async function submitProfile(profile: UserProfile): Promise<{ id: number }> {
  const res = await fetch(api("/api/profile"), {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(profile),
  });
  if (!res.ok) throw new Error("Erro ao salvar perfil");
  return res.json();
}

export async function getProfile(userId: number): Promise<UserProfile> {
  const res = await fetch(api(`/api/profile/${userId}`));
  if (!res.ok) throw new Error("Perfil não encontrado");
  return res.json();
}

export async function updateProfile(
  userId: number,
  patch: Partial<Pick<UserProfile, "enabled_categories" | "stoic_quotes" | "tone_preference">>
): Promise<UserProfile> {
  const res = await fetch(api(`/api/profile/${userId}`), {
    method: "PATCH",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(patch),
  });
  if (!res.ok) throw new Error("Erro ao atualizar perfil");
  return res.json();
}

export async function getBriefing(userId: number, opts?: { refresh?: boolean }) {
  const refresh = opts?.refresh ? "&refresh=true" : "";
  const res = await fetch(api(`/api/briefing/today?user_id=${userId}${refresh}`));
  if (!res.ok) {
    if (res.status === 404) throw new Error("Perfil não encontrado. Crie um novo perfil.");
    throw new Error("Erro ao carregar briefing");
  }
  return res.json();
}

export async function getBriefingHistory(userId: number): Promise<
  { id: number; date: string | null; top_count: number; preview_title: string | null; stoic_quote: string | null }[]
> {
  const res = await fetch(api(`/api/briefing/history?user_id=${userId}`));
  if (!res.ok) throw new Error("Erro ao carregar histórico");
  return res.json();
}

export async function getBriefingById(userId: number, briefingId: number) {
  const res = await fetch(api(`/api/briefing/${briefingId}?user_id=${userId}`));
  if (!res.ok) throw new Error("Briefing não encontrado");
  return res.json();
}

export async function getSources(): Promise<{
  categories: { id: string; label: string; feeds: string[]; feed_count: number }[];
}> {
  const res = await fetch(api("/api/sources"));
  if (!res.ok) throw new Error("Erro ao carregar fontes");
  return res.json();
}

export async function triggerIngest() {
  const res = await fetch(api("/api/ingest"), { method: "POST" });
  if (!res.ok) throw new Error("Erro na ingestão");
  return res.json();
}
