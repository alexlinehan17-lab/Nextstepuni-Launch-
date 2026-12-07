
/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
*/

import { initializeApp } from "firebase/app";
import { initializeAuth, browserLocalPersistence, indexedDBLocalPersistence } from "firebase/auth";
import { initializeFirestore, memoryLocalCache } from "firebase/firestore";
import { Capacitor } from "@capacitor/core";
import { configureFirebaseAppCheck } from "./firebaseAppCheck";

// Your web app's Firebase configuration
const firebaseConfig = {
  apiKey: "AIzaSyCoNBVVlJifQ_n3Pf1P1BA9QalOOcK0kNA",
  authDomain: "nextstepuni-app.firebaseapp.com",
  projectId: "nextstepuni-app",
  storageBucket: "nextstepuni-app.firebasestorage.app",
  messagingSenderId: "52864318610",
  appId: "1:52864318610:web:24f445c78a71f215c2ba4b",
  measurementId: "G-PJYB9DN2C9"
};

// Initialize Firebase
const app = initializeApp(firebaseConfig);

// Web App Check activates when the console-provisioned Enterprise site key is
// supplied at build time. Native shells use their registered App Attest / Play
// Integrity providers instead. Cloud Functions enforcement is independently
// gated by ENFORCE_APP_CHECK so every client can be observed before the backend
// begins rejecting unattested traffic.
const appCheckSiteKey = (import.meta as unknown as {
  env?: Record<string, string | undefined>;
}).env?.VITE_FIREBASE_APPCHECK_SITE_KEY;
configureFirebaseAppCheck(app, appCheckSiteKey);

// Export the necessary Firebase services to be used throughout the app.
//
// We use `initializeAuth` instead of the default `getAuth(app)` so the Auth
// SDK skips loading the gapi.iframes OAuth helper from apis.google.com. Inside
// Capacitor's WKWebView the `capacitor://localhost` origin fails CORS against
// that helper and can leave `onAuthStateChanged` waiting indefinitely.
export const auth = initializeAuth(app, {
  // A student stays signed in until they sign out, on the web as in the apps
  // (Alex, 7 December 2026: "if I sign in in a browser like chrome I SHOULD STAY
  // SIGNED IN until i sign out"). Web sign-in used to last only for the browser
  // session, so every new tab and every visit asked for it again. IndexedDB first,
  // localStorage where IndexedDB is unavailable. Privacy Notice 2026-12-07 says so.
  persistence: Capacitor.isNativePlatform() ? indexedDBLocalPersistence : [indexedDBLocalPersistence, browserLocalPersistence],
});
export const db = initializeFirestore(app, {
  // Do not put student records in a durable browser-wide Firestore cache. The
  // app's explicit, non-sensitive PDF cache remains available for offline use.
  localCache: memoryLocalCache(),
});

export default app;
