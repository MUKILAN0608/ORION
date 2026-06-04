import { useEffect, useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import { motion } from "framer-motion";
import { useAuth } from "../../context/AuthContext";

export function SignOutPage() {
  const auth = useAuth();
  const navigate = useNavigate();
  const [done, setDone] = useState(false);

  useEffect(() => {
    let cancelled = false;
    (async () => {
      try {
        if (auth.configured && auth.user) {
          await auth.logout();
        }
      } catch {
        /* still show signed-out UI */
      }
      if (!cancelled) setDone(true);
    })();
    return () => {
      cancelled = true;
    };
  }, [auth]);

  return (
    <div className="ox-auth-page ox-signout-page">
      <div className="ox-auth-page-bg" aria-hidden>
        <div className="ox-auth-page-gradient" />
      </div>
      <motion.div
        className="ox-signout-card"
        initial={{ opacity: 0, scale: 0.96 }}
        animate={{ opacity: 1, scale: 1 }}
        transition={{ duration: 0.4 }}
      >
        <img src="/orion_logo.png" alt="" width={64} height={64} className="ox-signout-logo" />
        <h1>{done ? "You are signed out" : "Signing out…"}</h1>
        <p>
          {done
            ? "Your session has ended securely. Research data in this browser remains until you clear site storage."
            : "Please wait while we end your secure session."}
        </p>
        <div className="ox-signout-actions">
          <Link to="/" className="ox-btn">
            Back to home
          </Link>
          <button type="button" className="ox-btn-primary" onClick={() => navigate("/sign-in")}>
            Sign in again
          </button>
        </div>
      </motion.div>
    </div>
  );
}
