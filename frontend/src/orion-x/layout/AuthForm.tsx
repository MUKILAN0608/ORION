import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { Mail } from "lucide-react";
import { useAuth } from "../../context/AuthContext";

type Mode = "signin" | "register";

type Props = {
  mode: Mode;
  redirectTo?: string;
};

export function AuthForm({ mode, redirectTo = "/app/brief" }: Props) {
  const auth = useAuth();
  const navigate = useNavigate();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [busy, setBusy] = useState(false);

  const afterAuth = () => navigate(redirectTo, { replace: true });

  const onEmailSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);
    setBusy(true);
    try {
      if (mode === "register") await auth.registerEmail(email, password);
      else await auth.signInEmail(email, password);
      afterAuth();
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
      afterAuth();
    } catch (err) {
      setError((err as Error).message || "Authentication failed.");
    } finally {
      setBusy(false);
    }
  };

  if (!auth.configured) {
    return (
      <div className="ox-auth-form-fallback">
        <p>Firebase is not configured. You can use the workspace without signing in.</p>
        <Link to="/app/brief" className="ox-btn-primary">
          Open workspace
        </Link>
      </div>
    );
  }

  if (auth.loading) {
    return <p className="ox-auth-form-loading">Connecting secure session…</p>;
  }

  return (
    <>
      <div className="ox-auth-form-oauth">
        <button type="button" className="ox-btn ox-auth-oauth-btn" disabled={busy} onClick={() => void onOAuth("google")}>
          Continue with Google
        </button>
        <button type="button" className="ox-btn ox-auth-oauth-btn" disabled={busy} onClick={() => void onOAuth("github")}>
          Continue with GitHub
        </button>
      </div>
      <div className="ox-auth-form-divider">
        <span>or</span>
      </div>
      <form className="ox-auth-form" onSubmit={(e) => void onEmailSubmit(e)}>
        <label className="ox-auth-field">
          <Mail size={14} />
          <input
            type="email"
            autoComplete="email"
            placeholder="Work email"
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
          {mode === "register" ? "Create account" : "Sign in"}
        </button>
      </form>
    </>
  );
}
