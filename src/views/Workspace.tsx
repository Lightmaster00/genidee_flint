import React, { useEffect, useState } from "react";
import { api } from "../api";
import type { AlertItem, Block, Maturity, Question } from "../types";

function statusBadge(status: string) {
  const labels: Record<string, string> = {
    draft: "Draft",
    validated_human: "Validé Humain",
    completed_ai: "Complété IA",
    needs_arbitration: "À Arbitrer",
  };
  return <span className={`badge ${status}`}>{labels[status] || status}</span>;
}

export default function Workspace({ projectId }: { projectId: string }) {
  const [project, setProject] = useState<any>(null);
  const [maturity, setMaturity] = useState<Maturity | null>(null);
  const [blocks, setBlocks] = useState<Block[]>([]);
  const [alerts, setAlerts] = useState<AlertItem[]>([]);
  const [nextQuestions, setNextQuestions] = useState<Question[]>([]);
  const [current, setCurrent] = useState<Question | null>(null);
  const [answer, setAnswer] = useState("");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [notice, setNotice] = useState("");

  const refreshAll = async () => {
    try {
      const [p, m, n] = await Promise.all([
        api(`/projects/${projectId}`),
        api(`/projects/${projectId}/maturity`),
        api(`/projects/${projectId}/next`),
      ]);
      setProject(p);
      setMaturity(m);
      setBlocks(m.blocks || []);
      setAlerts(p.alerts || []);
      setNextQuestions(n.next_questions || []);
      setCurrent((n.next_questions || [])[0] || null);
      setAnswer("");
      setError("");
    } catch (e: any) {
      setError(e.message);
    }
  };

  useEffect(() => {
    refreshAll();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [projectId]);

  const submitAnswer = async (e: any) => {
    e.preventDefault();
    if (!current) return;
    setBusy(true);
    setError("");
    try {
      const value = current.type === "number" ? Number(answer) : answer;
      const res = await api(`/projects/${projectId}/answers`, {
        method: "POST",
        body: { qid: current.qid, value },
      });
      setAlerts(res.state.alerts || []);
      setBlocks(res.state.blocks || []);
      setMaturity(res.maturity);
      setNextQuestions(res.next_questions || []);
      setCurrent((res.next_questions || [])[0] || null);
      setAnswer("");
    } catch (e2: any) {
      setError(e2.message);
    } finally {
      setBusy(false);
    }
  };

  const generate = async () => {
    setBusy(true);
    setError("");
    try {
      await api(`/projects/${projectId}/generate`, { method: "POST" });
      await refreshAll();
      setNotice("Spécifications générées par l’IA (brouillon).");
    } catch (e: any) {
      setError(e.message);
    } finally {
      setBusy(false);
    }
  };

  const exportFile = async (format: string) => {
    try {
      const res = await fetch(`/api/projects/${projectId}/export?format=${format}`);
      const blob = await res.blob();
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = `cahier-des-charges-${projectId}.${format}`;
      a.click();
      URL.revokeObjectURL(url);
    } catch (e: any) {
      setError(e.message);
    }
  };

  const share = async () => {
    try {
      const res = await api(`/projects/${projectId}/share`, { method: "POST", body: { mode: "private" } });
      setNotice(`Lien de partage généré : ${res.share_url}`);
    } catch (e: any) {
      setError(e.message);
    }
  };

  const score = maturity?.score ?? project?.maturity_score ?? 0;
  const R = 60;
  const C = 2 * Math.PI * R;
  const offset = C * (1 - score / 100);

  if (!project) {
    return (
      <div className="app-shell">
        <div className="card">Projet introuvable. <a href="#/">Retour</a></div>
      </div>
    );
  }

  const grouped: Record<string, Block[]> = {};
  for (const b of blocks) {
    if (!grouped[b.pillar]) grouped[b.pillar] = [];
    grouped[b.pillar].push(b);
  }

  return (
    <div className="app-shell">
      <div className="topbar">
        <div>
          <a href="#/">← Projets</a>
          <h1 style={{ marginBottom: 4 }}>{project.name}</h1>
          <div className="muted small-text">{project.module} · {project.client_name ? `Client : ${project.client_name}` : ""}</div>
        </div>
        <div className="row">
          <button className="btn ghost small" onClick={generate} disabled={busy}>Générer les spécifications</button>
          <button className="btn ghost small" onClick={() => exportFile("markdown")}>Export Markdown</button>
          <button className="btn ghost small" onClick={() => exportFile("json")}>Export JSON</button>
          <button className="btn ghost small" onClick={() => exportFile("pdf")}>Export PDF</button>
          <button className="btn ghost small" onClick={share}>Partager</button>
        </div>
      </div>

      <div className="card">
        <div className="row" style={{ justifyContent: "space-between" }}>
          <div className="gauge-wrap">
            <svg width="140" height="140" viewBox="0 0 140 140">
              <circle cx="70" cy="70" r={R} fill="none" stroke="#232c4d" strokeWidth="12" />
              <circle cx="70" cy="70" r={R} fill="none" stroke="#6c8cff" strokeWidth="12" strokeLinecap="round" strokeDasharray={C} strokeDashoffset={offset} />
            </svg>
            <div className="gauge-center">
              <div style={{ fontSize: 28, fontWeight: 800 }}>{Math.round(score)}%</div>
              <div className="muted small-text">Maturité</div>
            </div>
          </div>
          <div style={{ flex: 1, minWidth: 220 }}>
            <h3 style={{ marginBottom: 8 }}>Piliers</h3>
            {Object.entries(maturity?.pillars || {}).map(([p, info]: any) => (
              <div key={p} style={{ marginBottom: 6 }}>
                <div className="row" style={{ justifyContent: "space-between" }}>
                  <span className="small-text">{p}</span>
                  <span className="small-text muted">{info.filled}/{info.total}</span>
                </div>
                <div style={{ background: "#232c4d", borderRadius: 999, height: 8 }}>
                  <div style={{ width: `${(info.score || 0) * 100}%`, background: "#6c8cff", height: 8, borderRadius: 999 }} />
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>

      {error && <div className="alert">{error}</div>}
      {notice && <div className="alert info">{notice}</div>}

      {alerts.length > 0 && (
        <div className="card">
          <h3>Alertes & incohérences</h3>
          {alerts.map((a) => (
            <div key={a.id} className={`alert ${a.severity === "critical" ? "" : a.severity === "warning" ? "warning" : "info"}`}>
              <strong>{a.severity}</strong> — {a.message}
            </div>
          ))}
        </div>
      )}

      <h2 className="section-title">Questionnement adaptatif</h2>
      {current ? (
        <div className="question-card">
          <div className="badge draft">{current.pillar}</div>
          <h2 style={{ marginTop: 10 }}>{current.title}</h2>
          {current.type === "number" ? (
            <input className="input" type="number" value={answer} onChange={(e) => setAnswer(e.target.value)} placeholder="Valeur…" />
          ) : (
            <textarea className="input" value={answer} onChange={(e) => setAnswer(e.target.value)} placeholder={current.placeholder || "Votre réponse…"} />
          )}
          <button className="btn" onClick={submitAnswer} disabled={busy || answer.trim() === ""}>
            {busy ? "…" : "Valider la réponse"}
          </button>
        </div>
      ) : (
        <div className="card">
          <h3>Parcours de maturation terminé</h3>
          <p className="muted">Toutes les questions du module ont été posées. Vous pouvez générer les spécifications IA.</p>
          <button className="btn" onClick={generate} disabled={busy}>Générer les spécifications</button>
        </div>
      )}

      <h2 className="section-title">Dossier structuré</h2>
      {Object.keys(grouped).map((pillar) => (
        <div className="card" key={pillar}>
          <h3>{pillar}</h3>
          {(grouped[pillar] || []).map((b) => (
            <div key={b.id} style={{ borderBottom: "1px solid #232c4d", paddingBottom: 12, marginBottom: 12 }}>
              <div className="row" style={{ justifyContent: "space-between" }}>
                <strong>{b.title}</strong>
                {statusBadge(b.status)}
              </div>
              <div className="small-text muted" style={{ marginTop: 6 }}>
                {Object.entries(b.content || {}).filter(([, v]: any) => v !== null && String(v).trim() !== "").map(([k, v]: any) => (
                  <div key={k}><strong>{k}</strong> : {String(v)}</div>
                ))}
              </div>
            </div>
          ))}
        </div>
      ))}
    </div>
  );
}
