import React, { useEffect, useState } from "react";
import { api, setToken } from "../api";
import type { Project } from "../types";

const MODULES = [
  { value: "logiciel", label: "Application / Logiciel" },
  { value: "jeu", label: "Jeu Vidéo" },
  { value: "diy", label: "DIY / Fabrication" },
  { value: "audiovisuel", label: "Audiovisuel" },
];

export default function Dashboard() {
  const [projects, setProjects] = useState<Project[]>([]);
  const [loading, setLoading] = useState(true);
  const [name, setName] = useState("");
  const [module, setModule] = useState("logiciel");
  const [brief, setBrief] = useState("");
  const [error, setError] = useState("");

  const load = async () => {
    try {
      const data = await api("/projects");
      setProjects(data);
    } catch (e: any) {
      setError(e.message);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    load();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  const create = async (e: any) => {
    e.preventDefault();
    setError("");
    try {
      const data = await api("/projects", { method: "POST", body: { name, module, brief } });
      window.location.hash = `#/projects/${data.id}`;
    } catch (err: any) {
      setError(err.message);
    }
  };

  const remove = async (id: string) => {
    if (!confirm("Supprimer ce projet ?")) return;
    try {
      await api(`/projects/${id}`, { method: "DELETE" });
      await load();
    } catch (e: any) {
      setError(e.message);
    }
  };

  const exportFile = async (id: string, format: string) => {
    try {
      const res = await fetch(`/api/projects/${id}/export?format=${format}`);
      if (format === "json") {
        const data = await res.json();
        const blob = new Blob([JSON.stringify(data, null, 2)], { type: "application/json" });
        const url = URL.createObjectURL(blob);
        const a = document.createElement("a");
        a.href = url;
        a.download = `cahier-des-charges-${id}.json`;
        a.click();
        URL.revokeObjectURL(url);
        return;
      }
      const blob = await res.blob();
      const url = URL.createObjectURL(blob);
      const a = document.createElement("a");
      a.href = url;
      a.download = `cahier-des-charges-${id}.${format}`;
      a.click();
      URL.revokeObjectURL(url);
    } catch (e: any) {
      setError(e.message);
    }
  };

  const logout = async () => {
    setToken(null);
    window.location.hash = "#/";
  };

  return (
    <div className="app-shell">
      <div className="topbar">
        <div className="brand">Genidee Flint</div>
        <button className="btn ghost small" onClick={logout}>Déconnexion</button>
      </div>

      <div className="card">
        <h2>Nouveau projet</h2>
        <form onSubmit={create}>
          <div className="label">Nom du projet</div>
          <input className="input" value={name} onChange={(e) => setName(e.target.value)} placeholder="Ex. : App de devis artisans" required />
          <div className="label">Module / domaine</div>
          <select className="input" value={module} onChange={(e) => setModule(e.target.value)}>
            {MODULES.map((m) => (
              <option key={m.value} value={m.value}>{m.label}</option>
            ))}
          </select>
          <div className="label">Brief brut (optionnel)</div>
          <textarea className="input" value={brief} onChange={(e) => setBrief(e.target.value)} placeholder="Une phrase d'idée, notes, contexte…" />
          {error && <div className="alert">{error}</div>}
          <button className="btn" type="submit">Créer le projet</button>
        </form>
      </div>

      <h3 className="section-title">Projets ({projects.length})</h3>
      {loading && <div className="card">Chargement…</div>}
      {projects.map((p) => (
        <div className="card" key={p.id}>
          <div className="row" style={{ justifyContent: "space-between" }}>
            <div>
              <h3 style={{ margin: 0 }}>{p.name}</h3>
              <div className="muted small-text">{MODULES.find((m) => m.value === p.module)?.label || p.module} · Score de maturité : {Math.round(p.maturity_score || 0)}%</div>
            </div>
            <div className="row">
              <a className="btn small" href={`#/projects/${p.id}`}>Ouvrir</a>
              <button className="btn ghost small" onClick={() => window.location.hash = `#/projects/${p.id}`}>Cadrer</button>
              <button className="btn ghost small" onClick={() => exportFile(p.id, "markdown")}>MD</button>
              <button className="btn ghost small" onClick={() => exportFile(p.id, "json")}>JSON</button>
              <button className="btn ghost small" onClick={() => exportFile(p.id, "pdf")}>PDF</button>
              <button className="btn ghost small" onClick={() => remove(p.id)}>Supprimer</button>
            </div>
          </div>
        </div>
      ))}
    </div>
  );
}
