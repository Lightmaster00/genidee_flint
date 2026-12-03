import React, { useEffect, useState } from "react";
import Auth from "./views/Auth";
import Dashboard from "./views/Dashboard";
import SharedView from "./views/SharedView";
import Workspace from "./views/Workspace";
import { useAuthUser } from "./api";

function getHash(): string {
  const h = window.location.hash || "#/";
  return h.startsWith("#") ? h.slice(1) : h;
}

export default function App() {
  const { user, loading, refresh } = useAuthUser();
  const [hash, setHash] = useState(getHash());

  useEffect(() => {
    const onChange = () => setHash(getHash());
    window.addEventListener("hashchange", onChange);
    return () => window.removeEventListener("hashchange", onChange);
  }, []);

  if (loading) {
    return <div className="app-shell">Chargement…</div>;
  }

  if (!user) {
    return <Auth onAuth={refresh} />;
  }

  const parts = hash.split("/").filter(Boolean);
  if (parts[0] === "s" && parts[1]) {
    return <SharedView token={parts[1]} />;
  }
  if (parts[0] === "projects" && parts[1]) {
    return <Workspace projectId={parts[1]} />;
  }
  return <Dashboard />;
}
