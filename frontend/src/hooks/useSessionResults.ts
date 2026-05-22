import { useCallback } from "react";
import type { OrionResult } from "../types/orion";

const STORAGE_KEY = "orion-x-session-results";

function loadAll(): Record<string, OrionResult> {
  try {
    const raw = sessionStorage.getItem(STORAGE_KEY);
    if (!raw) return {};
    return JSON.parse(raw) as Record<string, OrionResult>;
  } catch {
    return {};
  }
}

function saveAll(data: Record<string, OrionResult>, touchId?: string) {
  const keys = Object.keys(data);
  const ordered =
    touchId && keys.includes(touchId)
      ? [...keys.filter((k) => k !== touchId), touchId]
      : keys;
  const keep = ordered.slice(-20);
  const trimmed: Record<string, OrionResult> = {};
  for (const k of keep) trimmed[k] = data[k];
  sessionStorage.setItem(STORAGE_KEY, JSON.stringify(trimmed));
}

export function useSessionResults() {
  const saveResult = useCallback((sessionId: string, result: OrionResult) => {
    const all = loadAll();
    all[sessionId] = result;
    saveAll(all, sessionId);
  }, []);

  const loadResult = useCallback((sessionId: string): OrionResult | null => {
    return loadAll()[sessionId] ?? null;
  }, []);

  const deleteResult = useCallback((sessionId: string) => {
    const all = loadAll();
    delete all[sessionId];
    saveAll(all);
  }, []);

  return { saveResult, loadResult, deleteResult };
}
