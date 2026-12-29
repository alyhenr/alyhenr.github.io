export type GuacheOptions = {
  /** `phone` (860 × 1862) or `desktop` (1920 × 1200). To change it, destroy and mount again. */
  size?: "phone" | "desktop";
  /** Where the scroll is, 0 to 1. */
  progress?: number;
  /** Once, when the drawing for the current progress is on screen. */
  onReady?: () => void;
  /** It can't play: the canvas is already gone, show the stills. */
  onError?: (reason: string) => void;
};
export type Guache = { update(next: { progress?: number }): void; destroy(): void };
export function mount(host: HTMLElement, options?: GuacheOptions): Guache;
