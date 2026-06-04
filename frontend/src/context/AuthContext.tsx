import {
  createContext,
  useCallback,
  useContext,
  useEffect,
  useMemo,
  useState,
  type ReactNode,
} from "react";
import {
  createUserWithEmailAndPassword,
  onAuthStateChanged,
  signInWithEmailAndPassword,
  signInWithPopup,
  signOut,
  type User,
} from "firebase/auth";
import { getFirebase, isFirebaseConfigured } from "../lib/firebase";

export type AuthRole = "researcher" | "admin";

type AuthContextValue = {
  user: User | null;
  role: AuthRole;
  loading: boolean;
  configured: boolean;
  signInGoogle: () => Promise<void>;
  signInGithub: () => Promise<void>;
  signInEmail: (email: string, password: string) => Promise<void>;
  registerEmail: (email: string, password: string) => Promise<void>;
  logout: () => Promise<void>;
};

const AuthContext = createContext<AuthContextValue | null>(null);

function resolveRole(user: User | null): AuthRole {
  if (!user) return "researcher";
  const claim = (user as User & { role?: string }).role;
  return claim === "admin" ? "admin" : "researcher";
}

export function AuthProvider({ children }: { children: ReactNode }) {
  const configured = isFirebaseConfigured();
  const [user, setUser] = useState<User | null>(null);
  const [loading, setLoading] = useState(configured);

  useEffect(() => {
    if (!configured) {
      setLoading(false);
      return;
    }
    const fb = getFirebase();
    if (!fb) {
      setLoading(false);
      return;
    }
    return onAuthStateChanged(fb.auth, (next) => {
      setUser(next);
      setLoading(false);
    });
  }, [configured]);

  const signInGoogle = useCallback(async () => {
    const fb = getFirebase();
    if (!fb) throw new Error("Firebase is not configured.");
    await signInWithPopup(fb.auth, fb.googleProvider);
  }, []);

  const signInGithub = useCallback(async () => {
    const fb = getFirebase();
    if (!fb) throw new Error("Firebase is not configured.");
    await signInWithPopup(fb.auth, fb.githubProvider);
  }, []);

  const signInEmail = useCallback(async (email: string, password: string) => {
    const fb = getFirebase();
    if (!fb) throw new Error("Firebase is not configured.");
    await signInWithEmailAndPassword(fb.auth, email.trim(), password);
  }, []);

  const registerEmail = useCallback(async (email: string, password: string) => {
    const fb = getFirebase();
    if (!fb) throw new Error("Firebase is not configured.");
    await createUserWithEmailAndPassword(fb.auth, email.trim(), password);
  }, []);

  const logout = useCallback(async () => {
    const fb = getFirebase();
    if (!fb) return;
    await signOut(fb.auth);
  }, []);

  const value = useMemo<AuthContextValue>(
    () => ({
      user,
      role: resolveRole(user),
      loading,
      configured,
      signInGoogle,
      signInGithub,
      signInEmail,
      registerEmail,
      logout,
    }),
    [user, loading, configured, signInGoogle, signInGithub, signInEmail, registerEmail, logout]
  );

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth(): AuthContextValue {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error("useAuth must be used within AuthProvider");
  return ctx;
}
