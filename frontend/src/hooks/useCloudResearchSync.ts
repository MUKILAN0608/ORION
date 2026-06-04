import { useEffect, useRef } from "react";
import { useAuth } from "../context/AuthContext";
import { fetchCloudResult, fetchCloudSessions } from "../lib/cloudSync";
import { isFirebaseConfigured } from "../lib/firebase";
import type { ResearchSession } from "../types/researchSession";

type Options = {
  mergeSessions: (remote: ResearchSession[]) => void;
  hydrateResult: (sessionId: string, result: import("../types/orion").OrionResult) => void;
};

export function useCloudResearchSync({ mergeSessions, hydrateResult }: Options) {
  const auth = useAuth();
  const syncedForUser = useRef<string | null>(null);

  useEffect(() => {
    if (!isFirebaseConfigured()) return;
    const uid = auth.user?.uid;
    if (auth.loading) return;
    if (!uid) {
      syncedForUser.current = null;
      return;
    }
    if (syncedForUser.current === uid) return;
    syncedForUser.current = uid;

    let cancelled = false;
    (async () => {
      try {
        const remote = await fetchCloudSessions();
        if (cancelled || !remote.length) return;
        mergeSessions(remote);
        for (const session of remote.slice(0, 8)) {
          if (session.status !== "complete") continue;
          const result = await fetchCloudResult(session.id);
          if (cancelled || !result) continue;
          hydrateResult(session.id, result);
        }
      } catch (err) {
        console.warn("[ORION] Cloud sync pull failed:", err);
      }
    })();

    return () => {
      cancelled = true;
    };
  }, [auth.loading, auth.user, mergeSessions, hydrateResult]);
}
