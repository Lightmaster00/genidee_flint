import { useEffect, useState } from "react";
import type { AlertItem, Block, Maturity, Project, Question, User } from "./types";

const TOKEN_KEY = "genidee_token";

export function getToken(): string | null {
  return localStorage.getItem(TOKEN_KEY);
}

export function setToken(token: string | null) {
  if (token) localStorage.setItem(TOKEN_KEY, token);
  else localStorage.removeItem(TOKEN_KEY);
}

export async function api(path: string, options: any = {}) {
  const token = getToken();
  const res = await fetch(`/api${path}`, {
    ...options,
    headers: {
      "Content-Type": "application/json",
      ...(token ? { Authorization: `Bearer ${token}` } : {}),
      ...(options.headers || {}),
    },
    body: options.body ? JSON.stringify(options.body) : undefined,
  });
  const data = await res.json().catch(() => ({}));
  if (!res.ok) throw new Error(data.detail || `Erreur ${res.status}`);
  return data;
}

export function useAuthUser(): { user: User | null; loading: boolean; refresh: () => void } {
  const [user, setUser] = useState<User | null>(null);
  const [loading, setLoading] = useState(true);
  const load = async () => {
    try {
      const data = await api("/auth/me");
      setUser(data);
    } catch {
      setUser(null);
    } finally {
      setLoading(false);
    }
  };
  useEffect(() => {
    load();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);
  return { user, loading, refresh: load };
}

export function useProject(projectId: string | null, enabled: boolean): {
  project: Project | null;
  maturity: Maturity | null;
  loading: boolean;
  refresh: () => void;
} {
  const [project, setProject] = useState<Project | null>(null);
  const [maturity, setMaturity] = useState<Maturity | null>(null);
  const [loading, setLoading] = useState(false);

  const load = async () => {
    if (!projectId) return;
    setLoading(true);
    try {
      const [p, m] = await Promise.all([
        api(`/projects/${projectId}`),
        api(`/projects/${projectId}/maturity`),
      ]);
      setProject(p);
      setMaturity(m);
    } catch (e: any) {
      setProject(null);
      setMaturity(null);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    if (enabled && projectId) load();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [projectId, enabled]);

  return { project, maturity, loading, refresh: load };
}
