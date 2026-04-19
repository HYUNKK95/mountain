const API = "/api/v1";

export async function req<T>(
  method: string,
  path: string,
  body?: unknown,
): Promise<T> {
  const res = await fetch(`${API}${path}`, {
    method,
    headers: { "Content-Type": "application/json" },
    body: body ? JSON.stringify(body) : undefined,
  });
  if (!res.ok) {
    const txt = await res.text().catch(() => "");
    throw new Error(`${res.status} ${res.statusText}: ${txt}`);
  }
  return (await res.json()) as T;
}

export type Session = {
  id: number;
  title: string;
  active: boolean;
  current_turn: number;
  current_day: number;
  current_season: string;
  current_weather: string;
  llm_provider: string;
};

export type Character = {
  id: number;
  session_id: number;
  name: string;
  background_key: string;
  tier: string;
  constitution: string;
  stats: Record<string, number>;
  resources: Record<string, number>;
  reputation: number;
  money_mun: number;
  current_location: string;
  auto_correction_notes: string[];
};

export type TurnResponse = {
  scene_id: number;
  turn_index: number;
  narration: string;
  status_box_text: string;
  state_diff: Record<string, unknown>;
  retrieval_trace: { selected: string[] };
  warnings: string[];
};
