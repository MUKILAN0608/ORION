import { useCallback } from "react";
import type { OrionResult } from "../types/orion";
import { compactOrionResult } from "../utils/compactResult";

export type ResearchVersion = {
  id: string;
  sessionId: string;
  topic: string;
  createdAt: string;
  result: OrionResult;
  label: string;
};

const STORAGE_KEY = "orion-x-versions";
const MAX_PER_SESSION = 8;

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
  try {
    sessionStorage.setItem(STORAGE_KEY, JSON.stringify(versions.slice(-120)));
  } catch (e) {
    const err = e as DOMException;
    if (err?.name === "QuotaExceededError") {
      const trimmed = versions.slice(-40).map((v) => ({
        ...v,
        result: compactOrionResult(compactOrionResult(v.result)),
      }));
      try {
        sessionStorage.setItem(STORAGE_KEY, JSON.stringify(trimmed));
      } catch {
        sessionStorage.removeItem(STORAGE_KEY);
      }
      return;
    }
    throw e;
  }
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
    ): ResearchVersion | null => {
      try {
        const all = loadAll();
        const sessionVersions = all.filter((v) => v.sessionId === sessionId);
        const n = sessionVersions.length + 1;
        const version: ResearchVersion = {
          id: crypto.randomUUID(),
          sessionId,
          topic,
          createdAt: new Date().toISOString(),
          result: compactOrionResult(result),
          label: `v${n}${meta?.elapsedSeconds != null ? ` · ${meta.elapsedSeconds}s` : ""}`,
        };
        const trimmed = [
          ...all.filter((v) => v.sessionId !== sessionId).slice(-60),
          ...sessionVersions.slice(-(MAX_PER_SESSION - 1)),
          version,
        ];
        saveAll(trimmed);
        return version;
      } catch {
        return null;
      }
    },
    []
  );

  const getVersion = useCallback((versionId: string): ResearchVersion | null => {
    return loadAll().find((v) => v.id === versionId) ?? null;
  }, []);

  return { listForSession, appendVersion, getVersion };
}
