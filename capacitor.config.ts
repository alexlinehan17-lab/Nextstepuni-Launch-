import type { CapacitorConfig } from '@capacitor/cli';

const config: CapacitorConfig = {
  appId: 'com.nextstepuni.app',
  appName: 'NextStepUni',
  webDir: 'dist',
  ios: {
    // Only the first instant: NextStepBridgeViewController then paints the layers behind the page the
    // launch screen's colour (dark when the phone is), and services/nativeBackground.ts the page's own.
    backgroundColor: '#FFFFFF',
    // The web app owns safe-area padding; native insets would apply it twice.
    contentInset: 'never',
  },
  plugins: {
    StatusBar: {
      overlaysWebView: true,
      style: 'LIGHT',
    },
    LocalNotifications: {
      // Android status-bar icon (res/drawable) and its tint.
      smallIcon: 'ic_stat_nextstepuni',
      iconColor: '#F26B1F',
      // iOS, when the app is open and a notification did not say otherwise.
      // The study timer always says (services/notifications: foreground).
      presentationOptions: ['banner', 'list', 'sound'],
    },
  },
  experimental: {
    ios: {
      spm: {
        packageOptions: {
          // Avoid the Firebase SwiftPM identity collision documented by the
          // Capacitor Firebase plugin. Requires Capacitor CLI 8.4+.
          '@capacitor-firebase/app-check': { symlink: true },
          // Keep SwiftPM identities stable when a worktree shares node_modules.
          '@capacitor/local-notifications': { symlink: true },
          '@capacitor/status-bar': { symlink: true },
        },
      },
    },
  },
};

export default config;
