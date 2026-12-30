/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * Move a floating control inside the frame. A coordinate is the fraction of
 * available travel, so the control stays in bounds as its size, the safe
 * area, the tab bar or the orientation changes. Only measure on interaction.
 */
import { useRef, useState, type KeyboardEvent, type MouseEvent, type PointerEvent } from 'react';

type Point = { x: number; y: number };
type Placement = Point & { docked: boolean };
const clamp = (n: number) => Math.max(0, Math.min(1, n));
const sideOf = (x: number) => x < 0.5 ? 0 : 1;
const TAP_SLOP = 7;
const SWIPE_DISTANCE = 32;

function measure(element: HTMLElement) {
  const box = element.getBoundingClientRect();
  const frame = element.parentElement!.getBoundingClientRect();
  const width = Math.max(0, frame.width - box.width);
  const height = Math.max(0, frame.height - box.height);
  const x = width ? clamp((box.left - frame.left) / width) : 1;
  const y = height ? clamp((box.top - frame.top) / height) : 1;
  return { x, y, width, height };
}

// On iOS the keyboard can cover the bottom of the layout viewport. Follow
// the visible area without interfering with the browser's own pinch zoom.
function fitViewport(frame: HTMLDivElement | null) {
  const viewport = window.visualViewport;
  if (!frame || !viewport) return;
  const fit = () => {
    if (viewport.scale !== 1) return;
    frame.style.marginTop = `${viewport.offsetTop}px`;
    frame.style.marginBottom = `${Math.max(0, window.innerHeight - viewport.height - viewport.offsetTop)}px`;
  };
  fit();
  viewport.addEventListener('resize', fit);
  viewport.addEventListener('scroll', fit);
  return () => {
    viewport.removeEventListener('resize', fit);
    viewport.removeEventListener('scroll', fit);
  };
}

export function useMovableFloat() {
  const item = useRef<HTMLElement>(null);
  const [placed, setPlaced] = useState<Placement | null>(null);
  const [preview, setPreview] = useState<Point | null>(null);
  const start = useRef<(ReturnType<typeof measure> & { id: number; left: number; top: number; time: number }) | null>(null);
  const moved = useRef(false);
  const docked = placed?.docked ?? false;
  const side = sideOf(placed?.x ?? 1) ? 'right' : 'left';

  function onPointerDown(e: PointerEvent<HTMLElement>) {
    if (e.button !== 0 || !e.isPrimary) return;
    // A previous button may have disappeared while pressed as time ran out.
    setPreview(null);
    moved.current = false;
    start.current = { ...measure(e.currentTarget), id: e.pointerId, left: e.clientX, top: e.clientY, time: e.timeStamp };
    // Keep an ordinary tap targeted at its own button, including taps on SVGs.
    const target = (e.target as Element).closest('button') ?? e.currentTarget;
    target.setPointerCapture?.(e.pointerId);
  }

  function move(e: PointerEvent<HTMLElement>, release: boolean) {
    const from = start.current;
    if (!from || e.pointerId !== from.id) return;
    if (release) start.current = null;
    const dx = e.clientX - from.left;
    const dy = e.clientY - from.top;
    if (!moved.current && Math.hypot(dx, dy) < TAP_SLOP) return;
    if (!moved.current && !release) {
      // Capture on the stable wrapper once this is a drag. A countdown can
      // replace the pause button with the finish actions under the finger.
      e.currentTarget.setPointerCapture?.(e.pointerId);
    }
    moved.current = true;
    const x = from.width ? clamp(from.x + dx / from.width) : from.x;
    const y = from.height ? clamp(from.y + dy / from.height) : from.y;
    if (!release) {
      setPreview({ x, y });
      return;
    }

    setPreview(null);
    const horizontal = Math.abs(dx) >= SWIPE_DISTANCE && Math.abs(dx) > Math.abs(dy);
    if (docked) {
      // Slide along either edge or carry the tab across. Pull it a short
      // way towards the centre to recover the controls on the same side.
      const pull = horizontal && sideOf(x) === sideOf(from.x) && dx * (0.5 - from.x) > 0;
      setPlaced({ x: sideOf(x), y, docked: !pull });
    } else {
      const distanceToEdge = (dx < 0 ? x : 1 - x) * from.width;
      const flick = e.pointerType !== 'mouse' && Math.abs(dx) / Math.max(1, e.timeStamp - from.time) > 0.5;
      const tuck = horizontal && (distanceToEdge < SWIPE_DISTANCE || flick);
      setPlaced({ x: tuck ? (dx < 0 ? 0 : 1) : x, y, docked: tuck });
    }
  }

  function cancel(e: PointerEvent<HTMLElement>) {
    if (e.pointerId !== start.current?.id) return;
    start.current = null;
    setPreview(null);
  }

  function onClickCapture(e: MouseEvent) {
    // A drag can still dispatch a click. Keyboard and assistive clicks have
    // detail zero, and a fresh pointer down always starts a new gesture.
    if (moved.current && e.detail !== 0) {
      e.preventDefault();
      e.stopPropagation();
    }
  }

  function toggleDock() {
    if (!item.current) return;
    const { x, y } = placed ?? measure(item.current);
    setPlaced({ x: sideOf(x), y, docked: !docked });
  }

  function onKeyDown(e: KeyboardEvent<HTMLElement>) {
    if (e.altKey || e.ctrlKey || e.metaKey || !['ArrowLeft', 'ArrowRight', 'ArrowUp', 'ArrowDown'].includes(e.key)) return;
    e.preventDefault();
    e.stopPropagation();
    const { x, y } = placed ?? measure(e.currentTarget);
    const step = e.key === 'ArrowUp' ? -0.1 : e.key === 'ArrowDown' ? 0.1 : 0;
    setPlaced({ x: step ? x : e.key === 'ArrowLeft' ? 0 : 1, y: clamp(y + step), docked });
  }

  const point = preview ?? placed;
  const left = point ? `${point.x * 100}%` : undefined;
  const top = point ? `${point.y * 100}%` : undefined;
  return {
    docked, side, toggleDock,
    frameProps: {
      ref: fitViewport,
      className: 'frame-float frame-float-top frame-float-bottom frame-float-left frame-float-right frame-float-area',
      'data-dock': docked ? side : undefined,
    },
    itemProps: {
      ref: item,
      'data-moving': preview ? '' : undefined,
      style: point ? { left, top, transform: `translate(-${left}, -${top})` } : undefined,
      onPointerDown,
      onPointerMove: (e: PointerEvent<HTMLElement>) => move(e, false),
      onPointerUp: (e: PointerEvent<HTMLElement>) => move(e, true),
      onPointerCancel: cancel,
      onLostPointerCapture: (e: PointerEvent<HTMLElement>) => {
        if (e.target === e.currentTarget || !moved.current) cancel(e);
      },
      onClickCapture, onKeyDown,
    },
  };
}
