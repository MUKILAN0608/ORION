import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import type { AgentMode, OrionResult } from "../types/orion";
import { checkHealth, runVNextPipeline } from "../api/client";
import { getMergedReferences } from "../utils/refs";
import { filterRefsByTopic } from "../utils/literaturePurify";
import { useResearchSessions } from "./useResearchSessions";
import { useSessionResults } from "./useSessionResults";
import { useResearchVersions } from "./useResearchVersions";

export interface PipelineConfig {
  topic: string;
  constraints: string[];
  depth: string;
  novelty: string;
  agentStrategy: string;
  compute: string;
  reasoningMode: string;
  strictDomainLock: boolean;
  agentMode: AgentMode;
  /** Literature filter — default last 5 calendar years */
  literatureYearMin: number;
  literatureYearMax: number;
}

function defaultLiteratureYears() {
  const y = new Date().getFullYear();
  return { literatureYearMin: y - 5, literatureYearMax: y };
}

export function useOrionPipeline() {
  const { sessions, upsertSession } = useResearchSessions();
  const { saveResult, loadResult } = useSessionResults();
  const { appendVersion } = useResearchVersions();
  const [sessionId, setSessionId] = useState<string>(() => crypto.randomUUID());
  const [config, setConfig] = useState<PipelineConfig>({
    topic: "",
    constraints: [],
    depth: "deep",
    novelty: "high",
    agentStrategy: "multi-swarm",
    compute: "cloud",
    reasoningMode: "hybrid",
    strictDomainLock: true,
    agentMode: "hybrid",
    ...defaultLiteratureYears(),
  });
  const [loading, setLoading] = useState(false);
  const [loadingStartedAt, setLoadingStartedAt] = useState<number | null>(null);
  const [loadingTick, setLoadingTick] = useState(0);
  const [error, setError] = useState<string | null>(null);
  const [successMsg, setSuccessMsg] = useState<string | null>(null);
  const [result, setResult] = useState<OrionResult | null>(null);
  const [apiOk, setApiOk] = useState<boolean | null>(null);
  const abortRef = useRef<AbortController | null>(null);

  useEffect(() => {
    checkHealth().then(setApiOk);
  }, []);

  useEffect(() => {
    if (!loading) {
      setLoadingStartedAt(null);
      return;
    }
    const id = window.setInterval(() => setLoadingTick((t) => t + 1), 1000);
    return () => window.clearInterval(id);
  }, [loading]);

  const launch = useCallback(async () => {
    const t = config.topic.trim();
    if (!t) {
      setError("Enter a research topic.");
      return;
    }
    abortRef.current?.abort();
    const ac = new AbortController();
    abortRef.current = ac;
    setLoading(true);
    setLoadingStartedAt(Date.now());
    setLoadingTick(0);
    setError(null);
    setSuccessMsg(null);
    const runId = sessionId;
    upsertSession({
      id: runId,
      topic: t,
      status: "running",
    });
    try {
      const resp = await runVNextPipeline(
        {
          topic: t,
          constraints: config.constraints.join(", "),
          strict_domain_lock: config.strictDomainLock,
          agent_mode: config.agentMode,
        },
        ac.signal
      );
      if (resp.status === "error" || !resp.result) {
        setError(resp.error || "Pipeline failed.");
        return;
      }
      setResult(resp.result);
      saveResult(runId, resp.result);
      appendVersion(runId, t, resp.result, { elapsedSeconds: resp.elapsed_seconds });
      const wfId =
        (resp.result as { distributed?: { workflow_id?: string } })?.distributed
          ?.workflow_id;
      upsertSession({
        id: runId,
        topic: t,
        status: "complete",
        workflowId: wfId,
      });
      setSuccessMsg(
        `Autonomous research completed in ${
          resp.elapsed_seconds != null ? `${resp.elapsed_seconds}s` : "—"
        }.`
      );
    } catch (e) {
      if ((e as Error).name === "AbortError") return;
      const msg = (e as Error).message || String(e);
      setError(msg);
      upsertSession({ id: runId, topic: t, status: "failed" });
    } finally {
      setLoading(false);
    }
  }, [config, sessionId, upsertSession, saveResult, appendVersion]);

  const startNewSession = useCallback(() => {
    setSessionId(crypto.randomUUID());
    setResult(null);
    setError(null);
    setSuccessMsg(null);
  }, []);

  const selectSession = useCallback(
    (id: string) => {
      const session = sessions.find((s) => s.id === id);
      if (!session) return;
      setSessionId(id);
      setConfig((c) => ({ ...c, topic: session.topic }));
      setResult(loadResult(id));
      setError(null);
      setSuccessMsg(null);
    },
    [sessions, loadResult]
  );

  const rawRefs = useMemo(
    () => (result ? getMergedReferences(result) : []),
    [result]
  );
  const topicForRefs =
    config.topic.trim() || (typeof result?.mission === "string" ? result.mission : "");
  const refs = useMemo(
    () => filterRefsByTopic(rawRefs, topicForRefs),
    [rawRefs, topicForRefs]
  );
  const workflowId =
    (result as { distributed?: { workflow_id?: string } } | null)?.distributed
      ?.workflow_id ?? null;

  const applySnapshot = useCallback(
    (id: string, topic: string, snapshot: OrionResult) => {
      setSessionId(id);
      setConfig((c) => ({ ...c, topic }));
      setResult(snapshot);
      setError(null);
      setSuccessMsg(null);
    },
    []
  );

  const loadingElapsedSec =
    loading && loadingStartedAt != null
      ? Math.floor((Date.now() - loadingStartedAt) / 1000)
      : 0;
  void loadingTick;

  return {
    config,
    setConfig,
    loading,
    loadingElapsedSec,
    error,
    successMsg,
    result,
    apiOk,
    refs,
    workflowId,
    launch,
    setError,
    sessions,
    sessionId,
    startNewSession,
    selectSession,
    applySnapshot,
  };
}
