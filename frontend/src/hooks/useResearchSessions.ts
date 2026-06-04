import { useCallback, useEffect, useState } from "react";
import { pushSessionToCloud } from "../lib/cloudSync";
import type { ResearchSession } from "../types/researchSession";

export type { ResearchSession };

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

function mergeByRecency(
  local: ResearchSession[],
  remote: ResearchSession[]
): ResearchSession[] {
  const byId = new Map<string, ResearchSession>();
  for (const session of [...remote, ...local]) {
    const existing = byId.get(session.id);
    if (!existing || new Date(session.updatedAt) > new Date(existing.updatedAt)) {
      byId.set(session.id, session);
    }
  }
  return [...byId.values()]
    .sort((a, b) => new Date(b.updatedAt).getTime() - new Date(a.updatedAt).getTime())
    .slice(0, 20);
}

export function useResearchSessions() {
  const [sessions, setSessions] = useState<ResearchSession[]>(loadSessions);

  useEffect(() => {
    saveSessions(sessions);
  }, [sessions]);

  const upsertSession = useCallback((patch: Partial<ResearchSession> & { id: string; topic: string }) => {
    setSessions((prev) => {
      const existing = prev.find((s) => s.id === patch.id);
      const next: ResearchSession = {
        id: patch.id,
        topic: patch.topic,
        status: patch.status ?? existing?.status ?? "running",
        workflowId: patch.workflowId ?? existing?.workflowId,
        updatedAt: new Date().toISOString(),
      };
      void pushSessionToCloud(next).catch((err) => {
        console.warn("[ORION] Cloud session push failed:", err);
      });
      const filtered = prev.filter((s) => s.id !== patch.id);
      return [next, ...filtered];
    });
  }, []);

  const mergeSessions = useCallback((remote: ResearchSession[]) => {
    if (!remote.length) return;
    setSessions((prev) => mergeByRecency(prev, remote));
  }, []);

  const clearSessions = useCallback(() => {
    setSessions([]);
    sessionStorage.removeItem(STORAGE_KEY);
  }, []);

  return { sessions, upsertSession, mergeSessions, clearSessions };
}
