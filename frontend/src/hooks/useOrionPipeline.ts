import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import type { AgentMode, OrionResult } from "../types/orion";
import {
  checkHealth,
  fetchVNextJobStatus,
  loadActiveJob,
  pollVNextJob,
  runVNextPipeline,
} from "../api/client";
import { getMergedReferences } from "../utils/refs";
import { filterRefsByTopic } from "../utils/literaturePurify";
import { useResearchSessions } from "./useResearchSessions";
import { useSessionResults } from "./useSessionResults";
import { useResearchVersions } from "./useResearchVersions";
import { hasUsableOrionResult } from "../utils/pipelineSuccess";
import { getCloudUserId } from "../lib/cloudSync";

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
  literatureYearMin: number;
  literatureYearMax: number;
}

function defaultLiteratureYears() {
  const y = new Date().getFullYear();
  return { literatureYearMin: y - 5, literatureYearMax: y };
}

export function useOrionPipeline() {
  const { sessions, upsertSession } = useResearchSessions();
  const { saveResult, loadResult, loadResultWithCloud, hydrateResult } = useSessionResults();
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

  const applySuccess = useCallback(
    (runId: string, t: string, resp: { result: OrionResult; elapsed_seconds?: number }) => {
      setResult(resp.result);
      setError(null);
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
      const halted = Boolean(resp.result.execution_gate_halted);
      const warnCount = (resp.result.research_pipeline_warnings || []).length;
      setSuccessMsg(
        `Research completed in ${
          resp.elapsed_seconds != null ? `${resp.elapsed_seconds}s` : "—"
        }${halted ? " (structured report available)" : ""}${
          warnCount ? " · advisories captured" : ""
        }.`
      );
    },
    [appendVersion, saveResult, upsertSession]
  );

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
    let completed = false;
    try {
      const resp = await runVNextPipeline(
        {
          topic: t,
          constraints: config.constraints.join(", "),
          strict_domain_lock: config.strictDomainLock,
          agent_mode: config.agentMode,
          user_id: getCloudUserId() || undefined,
        },
        ac.signal,
        { sessionId: runId }
      );
      if (!hasUsableOrionResult(resp.result)) {
        setError(resp.error || "Pipeline finished without a usable report.");
        upsertSession({ id: runId, topic: t, status: "failed" });
        return;
      }
      applySuccess(runId, t, {
        result: resp.result!,
        elapsed_seconds: resp.elapsed_seconds,
      });
      completed = true;
    } catch (e) {
      if ((e as Error).name === "AbortError") return;
      const active = loadActiveJob();
      if (active && active.sessionId === runId) {
        try {
          const status = await fetchVNextJobStatus(active.jobId);
          if (
            hasUsableOrionResult(status.result) &&
            (status.status === "completed" || status.status === "failed")
          ) {
            applySuccess(runId, t, {
              result: status.result!,
              elapsed_seconds: status.elapsed_seconds,
            });
            return;
          }
        } catch {
          /* fall through */
        }
      }
      if (completed) return;
      const msg = (e as Error).message || String(e);
      if (/quota|Storage/i.test(msg)) {
        setError(
          "Research finished on the server, but the browser could not store the full payload. Results remain in memory for this tab — export the report before closing."
        );
        upsertSession({ id: runId, topic: t, status: "complete" });
        return;
      }
      setError(msg);
      upsertSession({ id: runId, topic: t, status: "failed" });
    } finally {
      setLoading(false);
    }
  }, [applySuccess, config, sessionId, upsertSession]);

  // Resume polling if user refreshed while a background job was still running.
  useEffect(() => {
    const active = loadActiveJob();
    if (!active || loading) return;
    const saved = loadResult(active.sessionId);
    if (saved && hasUsableOrionResult(saved)) {
      setSessionId(active.sessionId);
      setConfig((c) => ({ ...c, topic: active.topic }));
      setResult(saved);
      upsertSession({
        id: active.sessionId,
        topic: active.topic,
        status: "complete",
      });
      return;
    }
    let cancelled = false;
    (async () => {
      try {
        const status = await fetchVNextJobStatus(active.jobId);
        if (cancelled) return;
        if (
          hasUsableOrionResult(status.result) &&
          (status.status === "completed" || status.status === "failed")
        ) {
          applySuccess(active.sessionId, active.topic, {
            result: status.result!,
            elapsed_seconds: status.elapsed_seconds,
          });
        } else if (status.status === "running" || status.status === "queued") {
          const resp = await pollVNextJob(active.jobId);
          if (!cancelled && hasUsableOrionResult(resp.result)) {
            applySuccess(active.sessionId, active.topic, {
              result: resp.result!,
              elapsed_seconds: resp.elapsed_seconds,
            });
          }
        }
      } catch {
        /* user can start a new run */
      }
    })();
    return () => {
      cancelled = true;
    };
  }, [applySuccess, loadResult, loading, upsertSession]);

  // Heal sidebar status when a session was marked failed but results were persisted.
  useEffect(() => {
    for (const s of sessions) {
      if (s.status !== "failed") continue;
      const saved = loadResult(s.id);
      if (hasUsableOrionResult(saved)) {
        upsertSession({
          id: s.id,
          topic: s.topic,
          status: "complete",
          workflowId: s.workflowId,
        });
      }
    }
  }, [sessions, loadResult, upsertSession]);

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
      const saved = loadResult(id);
      if (saved && hasUsableOrionResult(saved)) {
        setResult(saved);
        setError(null);
        setSuccessMsg("Loaded saved research from this session.");
        return;
      }
      setResult(null);
      setError(null);
      setSuccessMsg(null);
      void loadResultWithCloud(id).then((remote) => {
        if (remote && hasUsableOrionResult(remote)) {
          setResult(remote);
          setSuccessMsg("Loaded research from cloud sync.");
          return;
        }
        setError(session.status === "failed" ? "Previous run did not complete." : null);
      });
    },
    [sessions, loadResult, loadResultWithCloud]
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
      upsertSession({ id, topic, status: "complete" });
    },
    [upsertSession]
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
