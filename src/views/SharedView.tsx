import React, { useEffect, useState } from "react";
import { api } from "../api";
import type { Block } from "../types";

function statusBadge(status: string) {
  const labels: Record<string, string> = {
    draft: "Draft",
    validated_human: "Validé Humain",
    completed_ai: "Complété IA",
    needs_arbitration: "À Arbitrer",
  };
  return <span className={`badge ${status}`}>{labels[status] || status}</span>;
}

export default function SharedView({ token }: { token: string }) {
  const [data, setData] = useState<any>(null);
  const [error, setError] = useState("");
  const [commentFor, setCommentFor] = useState<string | null>(null);
  const [commentText, setCommentText] = useState("");
  const [author, setAuthor] = useState("Anonyme");

  const load = async () => {
    try {
      const d = await api(`/share/${token}`);
      setData(d);
      setError("");
    } catch (e: any) {
      setError(e.message);
    }
  };

  useEffect(() => {
    load();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [token]);

  const addComment = async (blockId: string) => {
    try {
      await api(`/share/${token}/comments`, { method: "POST", body: { block_id: blockId, text: commentText, author } });
      setCommentText("");
      setCommentFor(null);
      await load();
    } catch (e: any) {
      setError(e.message);
    }
  };

  if (error) {
    return <div className="app-shell"><div className="card">Lien invalide ou expiré.</div></div>;
  }
  if (!data) {
    return <div className="app-shell"><div className="card">Chargement…</div></div>;
  }

  const project = data.project;
  const blocks: Block[] = data.blocks || [];
  const grouped: Record<string, Block[]> = {};
  for (const b of blocks) {
    if (!grouped[b.pillar]) grouped[b.pillar] = [];
    grouped[b.pillar].push(b);
  }

  const commentsFor = (blockId: string) => (data.comments || []).filter((c: any) => c.block_id === blockId);

  return (
    <div className="app-shell">
      <div className="topbar">
        <div>
          <div className="brand">Genidee Flint</div>
          <h1 style={{ marginBottom: 4 }}>{project?.name}</h1>
          <div className="muted small-text">{project?.module} · Score : {(data.maturity?.score ?? project?.maturity_score ?? 0).toFixed(1)}%</div>
        </div>
      </div>

      <div className="card">
        <h2>Brief</h2>
        <p>{project?.brief || "—"}</p>
      </div>

      {Object.keys(grouped).map((pillar) => (
        <div className="card" key={pillar}>
          <h3>{pillar}</h3>
          {(grouped[pillar] || []).map((b) => (
            <div key={b.id} style={{ borderBottom: "1px solid #232c4d", paddingBottom: 12, marginBottom: 12 }}>
              <div className="row" style={{ justifyContent: "space-between" }}>
                <strong>{b.title}</strong>
                {statusBadge(b.status)}
              </div>
              <div className="small-text" style={{ marginTop: 6 }}>
                {Object.entries(b.content || {}).filter(([, v]: any) => v !== null && String(v).trim() !== "").map(([k, v]: any) => (
                  <div key={k}><strong>{k}</strong> : {String(v)}</div>
                ))}
              </div>
              <div style={{ marginTop: 10 }}>
                {commentFor === b.id ? (
                  <div>
                    <input className="input" value={author} onChange={(e) => setAuthor(e.target.value)} placeholder="Votre nom (optionnel)" />
                    <textarea className="input" value={commentText} onChange={(e) => setCommentText(e.target.value)} placeholder="Commentaire ou demande de précision…" />
                    <button className="btn small" onClick={() => addComment(b.id)} disabled={!commentText.trim()}>Envoyer</button>{" "}
                    <button className="btn ghost small" onClick={() => { setCommentFor(null); setCommentText(""); }}>Annuler</button>
                  </div>
                ) : (
                  <button className="btn ghost small" onClick={() => setCommentFor(b.id)}>Commenter / demander une précision</button>
                )}
              </div>
              {(commentsFor(b.id) || []).map((c: any) => (
                <div key={c.id} className="alert info" style={{ marginTop: 8 }}>
                  <strong>{c.author}</strong> — {c.text}
                </div>
              ))}
            </div>
          ))}
        </div>
      ))}
    </div>
  );
}
