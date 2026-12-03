import React, { useState } from "react";
import { api, setToken } from "../api";
import type { User } from "../types";

export default function Auth({ onAuth }: { onAuth: () => void }) {
  const [mode, setMode] = useState<"login" | "register">("login");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [name, setName] = useState("");
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  const submit = async (e: any) => {
    e.preventDefault();
    setBusy(true);
    setError("");
    try {
      const data = mode === "login"
        ? await api("/auth/login", { method: "POST", body: { email, password } })
        : await api("/auth/register", { method: "POST", body: { email, password, name } });
      setToken(data.token);
      await onAuth();
      window.location.hash = "#/";
    } catch (err: any) {
      setError(err.message || "Erreur");
      setBusy(false);
    }
  };

  return (
    <div className="app-shell">
      <div className="card" style={{ maxWidth: 420, margin: "40px auto" }}>
        <div className="brand" style={{ marginBottom: 8 }}>Genidee Flint</div>
        <h2>{mode === "login" ? "Connexion" : "Créer un compte"}</h2>
        <form onSubmit={submit}>
          <div className="label">Email</div>
          <input className="input" type="email" value={email} onChange={(e) => setEmail(e.target.value)} required />
          {mode === "register" && (
            <>
              <div className="label">Nom</div>
              <input className="input" value={name} onChange={(e) => setName(e.target.value)} />
            </>
          )}
          <div className="label">Mot de passe</div>
          <input className="input" type="password" value={password} onChange={(e) => setPassword(e.target.value)} required />
          {error && <div className="alert">{error}</div>}
          <button className="btn" type="submit" disabled={busy}>
            {busy ? "…" : mode === "login" ? "Se connecter" : "S’inscrire"}
          </button>
        </form>
        <div style={{ marginTop: 12 }} className="muted small-text">
          {mode === "login" ? "Pas de compte ? " : "Déjà un compte ? "}
          <a href="#/" onClick={(e) => { e.preventDefault(); setMode(mode === "login" ? "register" : "login"); }}>
            {mode === "login" ? "Créer un compte" : "Se connecter"}
          </a>
        </div>
      </div>
    </div>
  );
}
