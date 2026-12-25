import { useCallback, useEffect, useState } from 'react';
import { playsInApp } from './audioStorage';

export type MediaAvailability = 'pending' | 'ready' | 'unavailable';

/** Readiness belongs to a recording URL, never to the preceding card. A file the
 *  app has no copy of is unavailable from the start. */
export function useMediaAvailability(url: string, onChange?: (status: MediaAvailability) => void) {
  const [reported, setReported] = useState<{ url: string; status: MediaAvailability }>();
  const status = !playsInApp(url) ? 'unavailable' : reported?.url === url ? reported.status : 'pending';
  const update = useCallback((next: MediaAvailability) => {
    setReported(previous => previous?.url === url && previous.status === next
      ? previous : { url, status: next });
  }, [url]);
  useEffect(() => { onChange?.(status); }, [onChange, status, url]);
  return {
    status,
    onLoadStart: useCallback(() => update('pending'), [update]),
    onCanPlay: useCallback(() => update('ready'), [update]),
    onPlaying: useCallback(() => update('ready'), [update]),
    onError: useCallback(() => update('unavailable'), [update]),
  };
}
