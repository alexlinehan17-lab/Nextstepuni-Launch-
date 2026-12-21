/// <reference types="vite/client" />
/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * Marketing landing entry, served at /landing in production and
 * /landing-dev.html during local development.
 */

import React from 'react';
import { createRoot } from 'react-dom/client';
import { MotionGlobalConfig } from 'framer-motion';
import StudyHome from './components/landing/sections/StudyHome';
import './index.css';
import './components/landing/landing.css';
import './components/landing/study-home.css';
import './components/landing/star-rings.css';

// ?static=1 completes every Framer animation instantly. Screenshot tooling
// drives Chrome tabs that report visibilityState "hidden", where the frame
// loop never ticks and the page would freeze on its initial keyframes.
// ?demo=<markbank|atlas|planner|launchpad>&mode=<sub-tab id> preselects the
// playground (read in sections/Playground.tsx).
const params = new URLSearchParams(window.location.search);
if (params.get('static')) { MotionGlobalConfig.skipAnimations = true; document.documentElement.classList.add('landing-static'); }

const root = document.getElementById('root');
if (root) {
  createRoot(root).render(<StudyHome />);
}
