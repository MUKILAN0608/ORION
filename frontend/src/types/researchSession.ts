export type ResearchSession = {
  id: string;
  topic: string;
  status: "running" | "complete" | "failed";
  workflowId?: string;
  updatedAt: string;
};
