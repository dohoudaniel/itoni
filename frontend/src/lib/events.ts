// Fired after a reply is resolved or reopened, so the nav badge changes at once instead of
// waiting for its next poll. detail = change in the unresolved count (-1 per resolved reply).
export const REPLIES_CHANGED = "itoni:replies-changed";

export function notifyRepliesChanged(unresolvedDelta = 0): void {
  window.dispatchEvent(new CustomEvent<number>(REPLIES_CHANGED, { detail: unresolvedDelta }));
}
