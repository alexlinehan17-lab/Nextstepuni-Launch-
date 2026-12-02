import { fireEvent } from '@testing-library/react';

/** Use only in successful-media assessment tests; JSDOM never loads recordings. */
export const signalRenderedMediaReady = () => {
  document.querySelectorAll('audio, video').forEach(media => fireEvent.canPlay(media));
};
