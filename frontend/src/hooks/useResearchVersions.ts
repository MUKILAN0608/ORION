import { useCallback } from "react";
import type { OrionResult } from "../types/orion";

export type ResearchVersion = {
  id: string;
  sessionId: string;
  topic: string;
  createdAt: string;
  result: OrionResult;
  label: string;
};

const STORAGE_KEY = "orion-x-versions";
const MAX_PER_SESSION = 12;

function loadAll(): ResearchVersion[] {
  try {
    const raw = sessionStorage.getItem(STORAGE_KEY);
    if (!raw) return [];
    return JSON.parse(raw) as ResearchVersion[];
  } catch {
    return [];
  }
}

function saveAll(versions: ResearchVersion[]) {
  sessionStorage.setItem(STORAGE_KEY, JSON.stringify(versions.slice(-200)));
}

export function useResearchVersions() {
  const listForSession = useCallback((sessionId: string): ResearchVersion[] => {
    return loadAll()
      .filter((v) => v.sessionId === sessionId)
      .sort((a, b) => b.createdAt.localeCompare(a.createdAt));
  }, []);

  const appendVersion = useCallback(
    (
      sessionId: string,
      topic: string,
      result: OrionResult,
      meta?: { elapsedSeconds?: number }
    ) => {
      const all = loadAll();
      const sessionVersions = all.filter((v) => v.sessionId === sessionId);
      const n = sessionVersions.length + 1;
      const version: ResearchVersion = {
        id: crypto.randomUUID(),
        sessionId,
        topic,
        createdAt: new Date().toISOString(),
        result,
        label: `v${n}${meta?.elapsedSeconds != null ? ` · ${meta.elapsedSeconds}s` : ""}`,
      };
      const trimmed = [
        ...all.filter((v) => v.sessionId !== sessionId).slice(-100),
        ...sessionVersions.slice(-(MAX_PER_SESSION - 1)),
        version,
      ];
      saveAll(trimmed);
      return version;
    },
    []
  );

  const getVersion = useCallback((versionId: string): ResearchVersion | null => {
    return loadAll().find((v) => v.id === versionId) ?? null;
  }, []);

  return { listForSession, appendVersion, getVersion };
}
