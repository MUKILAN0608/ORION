import type { ReactNode } from "react";
import { useAuth } from "../../context/AuthContext";
import { AuthPanel } from "./AuthPanel";

type Props = {
  children: ReactNode;
  /** When true, blocks content until the user signs in (Firebase configured only). */
  requireAuth?: boolean;
};

export function AuthGate({ children, requireAuth = false }: Props) {
  const auth = useAuth();

  if (!auth.configured || !requireAuth) {
    return <>{children}</>;
  }

  if (auth.loading) {
    return (
      <div className="ox-auth-gate">
        <p className="ox-auth-gate-msg">Connecting secure session…</p>
      </div>
    );
  }

  if (auth.user) {
    return <>{children}</>;
  }

  return (
    <div className="ox-auth-gate">
      <div className="ox-auth-gate-card">
        <h2>Sign in to continue</h2>
        <p>Authenticate to launch research missions and sync sessions across devices.</p>
        <AuthPanel />
      </div>
    </div>
  );
}
