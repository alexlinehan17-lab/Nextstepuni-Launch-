import React from "react";
import { createRoot } from "react-dom/client";
import ResearchPage from "./components/research/ResearchPage";
import "./index.css";
import "./components/landing/landing.css";
import "./components/landing/study-home.css";
import "./components/research/research.css";
// Each Research document names its own view on the root element (research.html, research-around-the-corner.html).
const root = document.getElementById("root");
if (root) createRoot(root).render(<ResearchPage view={root.dataset.view === "the-choice-you-never-had" ? "the-choice-you-never-had" : root.dataset.view === "around-the-corner" ? "around-the-corner" : "index"} />);
