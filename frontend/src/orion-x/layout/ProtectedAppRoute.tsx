import { Navigate, useLocation } from "react-router-dom";
import type { ReactNode } from "react";
import { useAuth } from "../../context/AuthContext";
import { isAuthRequired } from "../../lib/firebase";

/** Gates /app only when VITE_REQUIRE_AUTH=true and Firebase is configured. */
export function ProtectedAppRoute({ children }: { children: ReactNode }) {
  const auth = useAuth();
  const location = useLocation();

  if (!isAuthRequired()) return <>{children}</>;

  if (auth.loading) {
    return (
      <div className="ox-auth-gate">
        <p className="ox-auth-gate-msg">Loading secure session…</p>
      </div>
    );
  }

  if (!auth.user) {
    const next = encodeURIComponent(location.pathname + location.search);
    return <Navigate to={`/sign-in?next=${next}`} replace />;
  }

  return <>{children}</>;
}
