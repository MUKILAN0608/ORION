import { useEffect, useRef, useState } from "react";
import { LogOut, Mail } from "lucide-react";
import { useAuth } from "../../context/AuthContext";

export function AuthPanel({ compact = false }: { compact?: boolean }) {
  const auth = useAuth();
  const panelRef = useRef<HTMLDivElement>(null);
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [mode, setMode] = useState<"signin" | "register">("signin");
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  useEffect(() => {
    const onFocusAuth = () => {
      panelRef.current?.scrollIntoView({ behavior: "smooth", block: "center" });
    };
    window.addEventListener("orion:focus-auth", onFocusAuth);
    return () => window.removeEventListener("orion:focus-auth", onFocusAuth);
  }, []);

  if (!auth.configured) return null;

  if (auth.loading) {
    return <div ref={panelRef} className="ox-auth-panel ox-auth-panel-compact">Connecting…</div>;
  }

  if (auth.user) {
    return (
      <div ref={panelRef} className={`ox-auth-panel ${compact ? "ox-auth-panel-compact" : ""}`}>
        <div className="ox-auth-user">
          <span className="ox-auth-avatar">{auth.user.email?.[0]?.toUpperCase() ?? "U"}</span>
          <div>
            <strong>{auth.user.displayName || auth.user.email || "Researcher"}</strong>
            <span className="ox-auth-role">{auth.role}</span>
          </div>
        </div>
        <button type="button" className="ox-btn ox-auth-logout" onClick={() => void auth.logout()}>
          <LogOut size={14} />
          Sign out
        </button>
      </div>
    );
  }

  const onEmailSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    setBusy(true);
    try {
      if (mode === "register") await auth.registerEmail(email, password);
      else await auth.signInEmail(email, password);
    } catch (err) {
      setError((err as Error).message || "Authentication failed.");
    } finally {
      setBusy(false);
    }
  };

  const onOAuth = async (provider: "google" | "github") => {
    setError(null);
    setBusy(true);
    try {
      if (provider === "google") await auth.signInGoogle();
      else await auth.signInGithub();
    } catch (err) {
      setError((err as Error).message || "Authentication failed.");
    } finally {
      setBusy(false);
    }
  };

  return (
    <div ref={panelRef} className={`ox-auth-panel ${compact ? "ox-auth-panel-compact" : ""}`}>
      <p className="ox-auth-title">Sign in to sync research sessions</p>
      <div className="ox-auth-oauth">
        <button type="button" className="ox-btn ox-auth-oauth-btn" disabled={busy} onClick={() => void onOAuth("google")}>
          Continue with Google
        </button>
        <button type="button" className="ox-btn ox-auth-oauth-btn" disabled={busy} onClick={() => void onOAuth("github")}>
          GitHub
        </button>
      </div>
      <form className="ox-auth-form" onSubmit={(e) => void onEmailSubmit(e)}>
        <label className="ox-auth-field">
          <Mail size={14} />
          <input
            type="email"
            autoComplete="email"
            placeholder="Email"
            value={email}
            onChange={(e) => setEmail(e.target.value)}
            required
          />
        </label>
        <label className="ox-auth-field">
          <input
            type="password"
            autoComplete={mode === "register" ? "new-password" : "current-password"}
            placeholder="Password"
            value={password}
            onChange={(e) => setPassword(e.target.value)}
            required
            minLength={6}
          />
        </label>
        {error && <p className="ox-auth-error">{error}</p>}
        <button type="submit" className="ox-btn-primary ox-auth-submit" disabled={busy}>
          {mode === "register" ? "Create account" : "Sign in with email"}
        </button>
      </form>
      <button
        type="button"
        className="ox-auth-toggle"
        onClick={() => setMode((m) => (m === "signin" ? "register" : "signin"))}
      >
        {mode === "signin" ? "Need an account? Register" : "Already have an account? Sign in"}
      </button>
    </div>
  );
}
