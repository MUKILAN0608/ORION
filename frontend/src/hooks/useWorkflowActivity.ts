import { useEffect, useRef, useState } from "react";
import { connectWorkflowStream } from "../api/distributed";

export type ActivityEvent = {
  id: string;
  time: string;
  message: string;
};

export function useWorkflowActivity(workflowId: string | null, active: boolean) {
  const [events, setEvents] = useState<ActivityEvent[]>([]);
  const wsRef = useRef<WebSocket | null>(null);

  useEffect(() => {
    if (!active) return;
    setEvents((prev) =>
      prev.length
        ? prev
        : [
            {
              id: "start",
              time: formatTime(new Date()),
              message: "Pipeline execution started",
            },
          ]
    );
  }, [active]);

  useEffect(() => {
    wsRef.current?.close();
    wsRef.current = null;
    if (!workflowId || !active) return;

    const ws = connectWorkflowStream(workflowId, (data) => {
      const message =
        typeof data.type === "string"
          ? [data.type, data.stage].filter(Boolean).join(" · ")
          : JSON.stringify(data).slice(0, 200);
      setEvents((prev) =>
        [
          {
            id: crypto.randomUUID(),
            time: formatTime(new Date()),
            message,
          },
          ...prev,
        ].slice(0, 24)
      );
    });
    wsRef.current = ws;
    return () => ws.close();
  }, [workflowId, active]);

  return events;
}

function formatTime(d: Date) {
  return d.toLocaleTimeString(undefined, {
    hour: "2-digit",
    minute: "2-digit",
    second: "2-digit",
  });
}
