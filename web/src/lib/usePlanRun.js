import { useEffect, useState, useSyncExternalStore } from 'react';
import { planRun } from '../live/planRun.js';

/* The clinic plan run and its trace (see src/live/planRun.js). */
export function usePlanRun() {
  useSyncExternalStore(planRun.subscribe, planRun.getVersion);
  return { run: planRun, ...planRun.getState() };
}

/* A clock for "running for …" labels; ticks only while active. */
export function useNow(active, every = 500) {
  const [now, setNow] = useState(() => Date.now());
  useEffect(() => {
    if (!active) return undefined;
    const id = setInterval(() => setNow(Date.now()), every);
    return () => clearInterval(id);
  }, [active, every]);
  return now;
}
