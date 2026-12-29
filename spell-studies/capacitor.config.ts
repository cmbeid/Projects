import type { CapacitorConfig } from '@capacitor/cli';
export default {
  appId: 'com.cmbeid.spellstudies',
  appName: 'Spell Studies',
  webDir: 'dist',
  backgroundColor: '#0b0a14',
  android: { backgroundColor: '#0b0a14' },
  plugins: { SystemBars: { style: 'DARK', initialViewportFitValueHint: 'cover' } },
} satisfies CapacitorConfig;
