import type { DebugHook } from './app/debug';

declare global {
  interface Window {
    /** Set once the first frames have been drawn. Browser tests wait for it. */
    __aadReady?: boolean;
    /** Present in development and with ?debug=1. */
    __aad?: DebugHook;
  }
}
