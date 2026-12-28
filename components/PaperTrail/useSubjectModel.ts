import { useEffect, useMemo, useState } from 'react';
import { isModelLoaded, isModelSubject, loadAtlasModel } from './atlasModel';

/** Direct visits can precede both revision tools. Fetch only the subjects in
 * the saved work. A failed download must never lock a student out of review. */
export function usePendingSubjectModels(rows: readonly { subjectId: string }[]): boolean {
  const missing = useMemo(() => [...new Set(rows.map(row => row.subjectId))]
    .filter(id => isModelSubject(id) && !isModelLoaded(id)), [rows]);
  const [settled, setSettled] = useState<string[]>();
  useEffect(() => {
    if (!missing.length) return;
    let live = true;
    void Promise.allSettled(missing.map(id => loadAtlasModel(id))).then(() => {
      if (live) setSettled(missing);
    });
    return () => { live = false; };
  }, [missing]);
  return missing.length > 0 && settled !== missing;
}

/** The planner and mock builder can open before either revision tool. Load only
 * the chosen course there too, so counts and filters use the reviewed parts. */
export function useSubjectModel(id: string | null | undefined) {
  const [, refresh] = useState(0);
  const [unavailable, setUnavailable] = useState<string>();
  const ready = !id || !isModelSubject(id) || isModelLoaded(id);
  useEffect(() => {
    if (!id || ready) return;
    let live = true;
    setUnavailable(undefined);
    loadAtlasModel(id).then(
      () => { if (live) refresh(n => n + 1); },
      () => { if (live) setUnavailable(id); },
    );
    return () => { live = false; };
  }, [id, ready]);
  return { ready, failed: !ready && unavailable === id };
}
