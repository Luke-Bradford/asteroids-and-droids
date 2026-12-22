export {};

declare global {
  interface Window {
    /** Set once the first frames have been drawn. Browser tests wait for it. */
    __aadReady?: boolean;
  }
}
