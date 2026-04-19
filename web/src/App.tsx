import React, { useEffect, useState } from "react";
import { req, Session, Character, TurnResponse } from "./api";

const BACKGROUNDS = [
  "구대문파_내문제자",
  "구대문파_속가제자",
  "구대문파_제명제자",
  "오대세가_적통",
  "오대세가_방계",
  "오대세가_서출",
  "강호_표국무사",
  "강호_유랑낭인",
  "강호_개방방도",
  "사도_사도말단",
  "사도_마교잔당",
  "특수_멸문가",
  "특수_폐공후예",
  "특수_새외출신",
];

type Turn = { user: string; narration: string; status: string; warnings: string[] };

export function App() {
  const [session, setSession] = useState<Session | null>(null);
  const [character, setCharacter] = useState<Character | null>(null);
  const [turns, setTurns] = useState<Turn[]>([]);
  const [input, setInput] = useState("");
  const [busy, setBusy] = useState(false);
  const [saves, setSaves] = useState<Record<string, { save_id: string; slot_type: string; turn_index: number }[]>>({
    auto: [],
    manual: [],
  });

  // 캐릭터 생성 폼
  const [name, setName] = useState("무명");
  const [gender, setGender] = useState("남");
  const [age, setAge] = useState(22);
  const [bg, setBg] = useState(BACKGROUNDS[7]);

  async function loadSaves() {
    try {
      const s = await req<Record<string, typeof saves.auto>>("GET", "/saves");
      setSaves({ auto: s.auto || [], manual: s.manual || [] });
    } catch (_) { /* ignore */ }
  }

  async function createSessionAndCharacter() {
    setBusy(true);
    try {
      const s = await req<Session>("POST", "/sessions", { title: name });
      setSession(s);
      const c = await req<Character>("POST", "/characters", {
        session_id: s.id,
        name,
        gender,
        age,
        background_key: bg,
      });
      setCharacter(c);
      setTurns([]);
      await loadSaves();
    } finally {
      setBusy(false);
    }
  }

  async function submitTurn(e: React.FormEvent) {
    e.preventDefault();
    if (!session || !input.trim()) return;
    setBusy(true);
    const userText = input;
    setInput("");
    try {
      const t = await req<TurnResponse>("POST", "/turns", {
        session_id: session.id,
        user_input: userText,
      });
      setTurns((prev) => [
        ...prev,
        {
          user: userText,
          narration: t.narration,
          status: t.status_box_text,
          warnings: t.warnings,
        },
      ]);
      const ch = await req<Character>("GET", `/characters/by-session/${session.id}`);
      setCharacter(ch);
      await loadSaves();
    } finally {
      setBusy(false);
    }
  }

  async function saveManual() {
    if (!session) return;
    await req("POST", "/saves/manual", { session_id: session.id });
    await loadSaves();
  }

  useEffect(() => {
    loadSaves();
  }, []);

  const latestStatus = turns.length ? turns[turns.length - 1].status : "";

  return (
    <div className="layout">
      <div className="main">
        <h2>정통 무협 스토리 엔진 — MVP</h2>
        {!session || !character ? (
          <section>
            <h3>캐릭터 생성</h3>
            <label>
              이름:{" "}
              <input value={name} onChange={(e) => setName(e.target.value)} />
            </label>{" "}
            <label>
              성별:{" "}
              <select value={gender} onChange={(e) => setGender(e.target.value)}>
                <option value="남">남</option>
                <option value="여">여</option>
              </select>
            </label>{" "}
            <label>
              나이:{" "}
              <input
                type="number"
                value={age}
                onChange={(e) => setAge(Number(e.target.value))}
                min={12}
                max={80}
                style={{ width: 80 }}
              />
            </label>{" "}
            <label>
              배경:{" "}
              <select value={bg} onChange={(e) => setBg(e.target.value)}>
                {BACKGROUNDS.map((b) => (
                  <option key={b} value={b}>{b}</option>
                ))}
              </select>
            </label>{" "}
            <button onClick={createSessionAndCharacter} disabled={busy}>
              입문
            </button>
          </section>
        ) : (
          <>
            <section>
              <small>
                세션 #{session.id} · 턴 {session.current_turn} · 위치{" "}
                {character.current_location}
              </small>
            </section>
            <section className="turn-history">
              {turns.map((t, i) => (
                <div className="turn" key={i}>
                  <h4>&gt; {t.user}</h4>
                  <pre>{t.narration}</pre>
                  {t.warnings.length > 0 && (
                    <div className="warn">{t.warnings.join(", ")}</div>
                  )}
                </div>
              ))}
            </section>
            <form className="compose" onSubmit={submitTurn}>
              <input
                style={{ flex: 1 }}
                placeholder="행동/대사를 자유롭게 입력…"
                value={input}
                onChange={(e) => setInput(e.target.value)}
                disabled={busy}
              />
              <button type="submit" disabled={busy || !input.trim()}>
                실행
              </button>
              <button type="button" onClick={saveManual} disabled={busy}>
                수동 세이브
              </button>
            </form>
          </>
        )}
      </div>
      <aside className="side status">
        <h3>상태창</h3>
        <pre>{latestStatus || "(아직 턴이 진행되지 않았습니다)"}</pre>
        <h3>세이브</h3>
        <div>
          <strong>자동</strong>
          <ul className="saves">
            {saves.auto.map((s) => (
              <li key={s.save_id}>
                {s.save_id} (t.{s.turn_index})
              </li>
            ))}
          </ul>
          <strong>수동</strong>
          <ul className="saves">
            {saves.manual.map((s) => (
              <li key={s.save_id}>
                {s.save_id} (t.{s.turn_index})
              </li>
            ))}
          </ul>
        </div>
      </aside>
    </div>
  );
}
