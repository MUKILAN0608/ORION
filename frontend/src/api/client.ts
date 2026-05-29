import type {
  VNextJobStartResponse,
  VNextJobStatusResponse,
  VNextRunRequest,
  VNextRunResponse,
} from "../types/orion";

const API_BASE = (import.meta.env.VITE_API_BASE || "").replace(/\/$/, "");
const JOB_STORAGE_KEY = "orion-x-active-job";

export type ActiveVNextJob = {
  jobId: string;
  sessionId: string;
  topic: string;
};

function parseErrorDetail(data: {
  error?: string;
  detail?: { error?: string; status?: string; elapsed_seconds?: number } | string;
}): string {
  const detail = data.detail;
  return (
    data.error ||
    (typeof detail === "object" && detail?.error) ||
    (typeof detail === "string" ? detail : null) ||
    "Request failed"
  );
}

function saveActiveJob(job: ActiveVNextJob) {
  try {
    sessionStorage.setItem(JOB_STORAGE_KEY, JSON.stringify(job));
  } catch {
    /* ignore */
  }
}

export function loadActiveJob(): ActiveVNextJob | null {
  try {
    const raw = sessionStorage.getItem(JOB_STORAGE_KEY);
    if (!raw) return null;
    return JSON.parse(raw) as ActiveVNextJob;
  } catch {
    return null;
  }
}

export function clearActiveJob() {
  sessionStorage.removeItem(JOB_STORAGE_KEY);
}

async function sleep(ms: number, signal?: AbortSignal): Promise<void> {
  await new Promise<void>((resolve, reject) => {
    const timer = window.setTimeout(resolve, ms);
    if (signal) {
      if (signal.aborted) {
        window.clearTimeout(timer);
        reject(new DOMException("Aborted", "AbortError"));
        return;
      }
      signal.addEventListener(
        "abort",
        () => {
          window.clearTimeout(timer);
          reject(new DOMException("Aborted", "AbortError"));
        },
        { once: true }
      );
    }
  });
}

export async function fetchVNextJobStatus(
  jobId: string,
  signal?: AbortSignal
): Promise<VNextJobStatusResponse> {
  const res = await fetch(`${API_BASE}/api/vnext/run/status/${encodeURIComponent(jobId)}`, {
    signal,
  });
  const data = (await res.json()) as VNextJobStatusResponse & {
    detail?: { error?: string } | string;
  };
  if (!res.ok) {
    throw new Error(parseErrorDetail(data) + ` (${res.status})`);
  }
  return data;
}

export async function pollVNextJob(
  jobId: string,
  signal?: AbortSignal,
  onStatus?: (status: VNextJobStatusResponse) => void
): Promise<VNextRunResponse> {
  const pollMs = Number(import.meta.env.VITE_VNEXT_POLL_MS || 4000);
  let networkErrors = 0;
  while (true) {
    if (signal?.aborted) {
      throw new DOMException("Aborted", "AbortError");
    }
    try {
      const data = await fetchVNextJobStatus(jobId, signal);
      networkErrors = 0;
      onStatus?.(data);
      if (data.status === "completed") {
        if (!data.result) {
          throw new Error("Pipeline completed but returned no result payload.");
        }
        return {
          status: "ok",
          result: data.result,
          elapsed_seconds: data.elapsed_seconds,
        };
      }
      if (data.status === "failed") {
        if (data.result) {
          return {
            status: "ok",
            result: data.result,
            elapsed_seconds: data.elapsed_seconds,
          };
        }
        throw new Error(data.error || "Pipeline failed on the server.");
      }
    } catch (e) {
      if ((e as Error).name === "AbortError") throw e;
      networkErrors += 1;
      if (networkErrors >= 8) throw e;
    }
    await sleep(pollMs, signal);
  }
}

export async function runVNextPipelineAsync(
  body: VNextRunRequest,
  signal?: AbortSignal,
  onStatus?: (status: VNextJobStatusResponse) => void,
  meta?: { sessionId?: string }
): Promise<VNextRunResponse & { job_id?: string }> {
  const startRes = await fetch(`${API_BASE}/api/vnext/run/async`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
    signal,
  });
  const startData = (await startRes.json()) as VNextJobStartResponse & {
    detail?: { error?: string } | string;
  };
  if (!startRes.ok) {
    throw new Error(parseErrorDetail(startData) + ` (${startRes.status})`);
  }
  if (meta?.sessionId) {
    saveActiveJob({
      jobId: startData.job_id,
      sessionId: meta.sessionId,
      topic: body.topic,
    });
  }
  const response = await pollVNextJob(startData.job_id, signal, onStatus);
  clearActiveJob();
  return { ...response, job_id: startData.job_id };
}

export async function runVNextPipeline(
  body: VNextRunRequest,
  signal?: AbortSignal,
  meta?: { sessionId?: string }
): Promise<VNextRunResponse> {
  const useAsync = import.meta.env.VITE_VNEXT_USE_ASYNC !== "false";
  if (useAsync) {
    return runVNextPipelineAsync(body, signal, undefined, meta);
  }
  const res = await fetch(`${API_BASE}/api/vnext/run`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
    signal,
  });
  const data = (await res.json()) as VNextRunResponse & {
    detail?: { error?: string; status?: string; elapsed_seconds?: number } | string;
  };
  if (!res.ok) {
    throw new Error(parseErrorDetail(data) + ` (${res.status})`);
  }
  if (data.status === "error") {
    throw new Error(data.error || "Pipeline failed");
  }
  if (!data.result) {
    throw new Error("Pipeline returned no result payload.");
  }
  return data;
}

export async function briefingChat(body: {
  message: string;
  topic: string;
  context?: Record<string, unknown>;
}): Promise<{ reply: string }> {
  const res = await fetch(`${API_BASE}/api/vnext/briefing`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
  const data = (await res.json()) as { reply?: string; detail?: string };
  if (!res.ok) {
    throw new Error(typeof data.detail === "string" ? data.detail : `Briefing failed (${res.status})`);
  }
  return { reply: data.reply || "" };
}

export async function checkHealth(): Promise<boolean> {
  try {
    const res = await fetch(`${API_BASE}/health`);
    return res.ok;
  } catch {
    return false;
  }
}

export function connectWorkflowStream(
  workflowId: string,
  onMessage: (data: Record<string, unknown>) => void,
  onError?: (err: Event) => void
): WebSocket {
  const proto = window.location.protocol === "https:" ? "wss:" : "ws:";
  const host = API_BASE
    ? new URL(API_BASE, window.location.origin).host
    : window.location.host;
  const ws = new WebSocket(`${proto}//${host}/api/distributed/ws/${workflowId}`);
  ws.onmessage = (ev) => {
    try {
      onMessage(JSON.parse(ev.data) as Record<string, unknown>);
    } catch {
      onMessage({ raw: ev.data });
    }
  };
  if (onError) ws.onerror = onError;
  return ws;
}
