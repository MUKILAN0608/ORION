import { Navigate, Route, Routes } from "react-router-dom";
import { ThemeProvider } from "./context/ThemeContext";
import { MarketingLandingPage } from "./orion-x/pages/MarketingLandingPage";
import OrionXApp from "./orion-x/OrionXApp";

/** Auth routes disabled for now — workspace is open without sign-in. */
export default function AppRoutes() {
  return (
    <ThemeProvider>
      <Routes>
        <Route path="/" element={<MarketingLandingPage />} />
        <Route path="/app/*" element={<OrionXApp />} />
        <Route path="/literature" element={<Navigate to="/app/literature" replace />} />
        <Route path="/methodology" element={<Navigate to="/app/methodology" replace />} />
        <Route path="/summary" element={<Navigate to="/app/summary" replace />} />
        <Route path="/diagnostics" element={<Navigate to="/app/diagnostics" replace />} />
        <Route path="/dashboard" element={<Navigate to="/app/summary" replace />} />
        <Route path="/export" element={<Navigate to="/app/summary" replace />} />
        <Route path="/sign-in" element={<Navigate to="/app/brief" replace />} />
        <Route path="/register" element={<Navigate to="/app/brief" replace />} />
        <Route path="/sign-out" element={<Navigate to="/" replace />} />
        <Route path="*" element={<Navigate to="/" replace />} />
      </Routes>
    </ThemeProvider>
  );
}
