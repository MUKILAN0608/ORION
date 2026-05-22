import { StrictMode } from "react";
import { createRoot } from "react-dom/client";
import OrionXApp from "./orion-x/OrionXApp";
import "./styles/orion-x.css";

createRoot(document.getElementById("root")!).render(
  <StrictMode>
    <OrionXApp />
  </StrictMode>
);
