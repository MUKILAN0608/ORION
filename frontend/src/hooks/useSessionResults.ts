import { useCallback } from "react";
import type { OrionResult } from "../types/orion";
import { compactOrionResult } from "../utils/compactResult";

const STORAGE_KEY = "orion-x-session-results";
const MAX_SESSIONS = 8;

function loadAll(): Record<string, OrionResult> {
  try {
    const raw = sessionStorage.getItem(STORAGE_KEY);
    if (!raw) return {};
    return JSON.parse(raw) as Record<string, OrionResult>;
  } catch {
    return {};
  }
}

function persist(data: Record<string, OrionResult>, touchId?: string): boolean {
  const keys = Object.keys(data);
  const ordered =
    touchId && keys.includes(touchId)
      ? [...keys.filter((k) => k !== touchId), touchId]
      : keys;
  let keep = ordered.slice(-MAX_SESSIONS);
  let trimmed: Record<string, OrionResult> = {};
  for (const k of keep) trimmed[k] = data[k];

  const tryWrite = (payload: Record<string, OrionResult>) => {
    sessionStorage.setItem(STORAGE_KEY, JSON.stringify(payload));
  };

  try {
    tryWrite(trimmed);
    return true;
  } catch (e) {
    const err = e as DOMException;
    if (err?.name !== "QuotaExceededError") throw e;
  }

  while (keep.length > 1) {
    keep = keep.slice(1);
    trimmed = {};
    for (const k of keep) trimmed[k] = data[k];
    try {
      tryWrite(trimmed);
      return true;
    } catch (e) {
      const err = e as DOMException;
      if (err?.name !== "QuotaExceededError") throw e;
    }
  }

  if (keep.length === 1) {
    const id = keep[0];
    const ultra = compactOrionResult(compactOrionResult(data[id]));
    try {
      tryWrite({ [id]: ultra });
      return true;
    } catch {
      sessionStorage.removeItem(STORAGE_KEY);
      return false;
    }
  }

  sessionStorage.removeItem(STORAGE_KEY);
  return false;
}

export function useSessionResults() {
  const saveResult = useCallback((sessionId: string, result: OrionResult) => {
    const all = loadAll();
    all[sessionId] = compactOrionResult(result);
    const ok = persist(all, sessionId);
    if (!ok) {
      console.warn("[ORION] Could not persist session result — storage quota exceeded.");
    }
  }, []);

  const loadResult = useCallback((sessionId: string): OrionResult | null => {
    return loadAll()[sessionId] ?? null;
  }, []);

  const deleteResult = useCallback((sessionId: string) => {
    const all = loadAll();
    delete all[sessionId];
    persist(all);
  }, []);

  const pruneStorage = useCallback(() => {
    const all = loadAll();
    const compacted: Record<string, OrionResult> = {};
    for (const [id, r] of Object.entries(all)) {
      compacted[id] = compactOrionResult(r);
    }
    persist(compacted);
  }, []);

  return { saveResult, loadResult, deleteResult, pruneStorage };
}
