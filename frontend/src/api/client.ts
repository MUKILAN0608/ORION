import type { VNextRunRequest, VNextRunResponse } from "../types/orion";

const API_BASE = (import.meta.env.VITE_API_BASE || "").replace(/\/$/, "");

export async function runVNextPipeline(
  body: VNextRunRequest,
  signal?: AbortSignal
): Promise<VNextRunResponse> {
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
    const detail = data.detail;
    const errMsg =
      data.error ||
      (typeof detail === "object" && detail?.error) ||
      (typeof detail === "string" ? detail : null) ||
      `Request failed (${res.status})`;
    throw new Error(errMsg);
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

/** Live MCP workflow events (WebSocket). */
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
