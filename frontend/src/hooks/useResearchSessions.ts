import { useCallback, useEffect, useState } from "react";

export type ResearchSession = {
  id: string;
  topic: string;
  status: "running" | "complete" | "failed";
  workflowId?: string;
  updatedAt: string;
};

const STORAGE_KEY = "orion-x-sessions";

function loadSessions(): ResearchSession[] {
  try {
    const raw = sessionStorage.getItem(STORAGE_KEY);
    if (!raw) return [];
    const parsed = JSON.parse(raw) as ResearchSession[];
    return Array.isArray(parsed) ? parsed : [];
  } catch {
    return [];
  }
}

function saveSessions(sessions: ResearchSession[]) {
  sessionStorage.setItem(STORAGE_KEY, JSON.stringify(sessions.slice(0, 20)));
}

export function useResearchSessions() {
  const [sessions, setSessions] = useState<ResearchSession[]>(loadSessions);

  useEffect(() => {
    saveSessions(sessions);
  }, [sessions]);

  const upsertSession = useCallback(
    (patch: Partial<ResearchSession> & { id: string; topic: string }) => {
      setSessions((prev) => {
        const existing = prev.find((s) => s.id === patch.id);
        const next: ResearchSession = {
          id: patch.id,
          topic: patch.topic,
          status: patch.status ?? existing?.status ?? "running",
          workflowId: patch.workflowId ?? existing?.workflowId,
          updatedAt: new Date().toISOString(),
        };
        const filtered = prev.filter((s) => s.id !== patch.id);
        return [next, ...filtered];
      });
    },
    []
  );

  const clearSessions = useCallback(() => {
    setSessions([]);
    sessionStorage.removeItem(STORAGE_KEY);
  }, []);

  return { sessions, upsertSession, clearSessions };
}
