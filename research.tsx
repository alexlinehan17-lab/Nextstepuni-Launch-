import React from "react";
import { createRoot } from "react-dom/client";
import ResearchPage from "./components/research/ResearchPage";
import "./index.css";
import "./components/landing/landing.css";
import "./components/landing/study-home.css";
import "./components/research/research.css";
// Each Research document names its own view on the root element (research.html, research-around-the-corner.html).
const root = document.getElementById("root");
if (root) {
  const view = root.dataset.view;
  const report = view === 'the-dropout-equation' || view === 'the-geography-of-ambition' || view === 'the-choice-you-never-had' || view === 'around-the-corner';
  createRoot(root).render(<ResearchPage view={report ? view : 'index'} />);
}
