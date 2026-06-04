import {
  collection,
  doc,
  getDoc,
  getDocs,
  limit,
  orderBy,
  query,
  setDoc,
  type Firestore,
} from "firebase/firestore";
import type { OrionResult } from "../types/orion";
import type { ResearchSession } from "../types/researchSession";
import { compactOrionResult } from "../utils/compactResult";
import { getFirebase, isFirebaseConfigured } from "./firebase";

const SESSION_LIMIT = 20;

function db(): Firestore | null {
  return getFirebase()?.db ?? null;
}

export function getCloudUserId(): string | null {
  const fb = getFirebase();
  return fb?.auth.currentUser?.uid ?? null;
}

export function cloudSyncEnabled(): boolean {
  return isFirebaseConfigured() && Boolean(getCloudUserId());
}

function sessionRef(uid: string, sessionId: string) {
  return doc(db()!, "users", uid, "research_sessions", sessionId);
}

function resultRef(uid: string, sessionId: string) {
  return doc(db()!, "users", uid, "research_sessions", sessionId, "payload", "result");
}

export async function pushSessionToCloud(session: ResearchSession): Promise<void> {
  const uid = getCloudUserId();
  const firestore = db();
  if (!uid || !firestore) return;
  await setDoc(
    sessionRef(uid, session.id),
    {
      id: session.id,
      topic: session.topic,
      status: session.status,
      workflowId: session.workflowId ?? null,
      updatedAt: session.updatedAt,
    },
    { merge: true }
  );
}

export async function pushResultToCloud(sessionId: string, result: OrionResult): Promise<void> {
  const uid = getCloudUserId();
  const firestore = db();
  if (!uid || !firestore) return;
  const compact = compactOrionResult(result);
  await setDoc(
    resultRef(uid, sessionId),
    {
      sessionId,
      savedAt: new Date().toISOString(),
      result: compact,
    },
    { merge: true }
  );
}

export async function fetchCloudSessions(): Promise<ResearchSession[]> {
  const uid = getCloudUserId();
  const firestore = db();
  if (!uid || !firestore) return [];
  const q = query(
    collection(firestore, "users", uid, "research_sessions"),
    orderBy("updatedAt", "desc"),
    limit(SESSION_LIMIT)
  );
  const snap = await getDocs(q);
  return snap.docs.map((item) => {
    const data = item.data() as Partial<ResearchSession>;
    return {
      id: String(data.id || item.id),
      topic: String(data.topic || "Research"),
      status: (data.status as ResearchSession["status"]) || "complete",
      workflowId: data.workflowId || undefined,
      updatedAt: String(data.updatedAt || new Date().toISOString()),
    };
  });
}

export async function fetchCloudResult(sessionId: string): Promise<OrionResult | null> {
  const uid = getCloudUserId();
  const firestore = db();
  if (!uid || !firestore) return null;
  const snap = await getDoc(resultRef(uid, sessionId));
  if (!snap.exists()) return null;
  const data = snap.data() as { result?: OrionResult };
  return data.result ?? null;
}
