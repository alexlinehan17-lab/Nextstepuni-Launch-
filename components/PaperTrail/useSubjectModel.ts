import { useEffect, useState } from 'react';
import { isModelLoaded, isModelSubject, loadAtlasModel } from './atlasModel';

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
