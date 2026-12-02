import React from 'react';
import { cleanup, fireEvent, render, screen } from '@testing-library/react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import BuildDrawer from '../components/journey/BuildDrawer';

afterEach(() => { cleanup(); vi.restoreAllMocks(); });

function setup(narrow = false) {
  vi.spyOn(HTMLElement.prototype, 'clientHeight', 'get').mockReturnValue(760);
  const originalMedia = window.matchMedia;
  vi.spyOn(window, 'matchMedia').mockImplementation(query => ({ ...originalMedia(query), matches: narrow }));
  return render(<BuildDrawer open><input aria-label="Selected tile" defaultValue="Library" /></BuildDrawer>);
}

// On a phone the drawer resizes (its grab line, the arrow keys, Smaller and Expand). On a laptop it has one
// height, the one it was drawn at: dragged or made smaller there it cut its filters off and squeezed its tiles
// (Alex, 2 Dec 2026: "It's possible to extend and contract it so it looks like this - Which just looks bad",
// "The small button makes it look like this, which just looks awful").
describe('Journey drawer resizing', () => {
  it('keeps keyboard resizing within the usable range on a phone', () => {
    setup(true);
    const slider = screen.getByRole('slider', { name: 'Build drawer height' });
    const value = () => Number(slider.getAttribute('aria-valuenow'));
    const start = value();
    fireEvent.keyDown(slider, { key: 'ArrowDown' });
    expect(value()).toBe(start - 24);
    fireEvent.keyDown(slider, { key: 'Home' });
    expect(value()).toBe(Number(slider.getAttribute('aria-valuemin')));
    fireEvent.keyDown(slider, { key: 'ArrowDown' });
    expect(value()).toBe(Number(slider.getAttribute('aria-valuemin')));
    fireEvent.keyDown(slider, { key: 'End' });
    fireEvent.keyDown(slider, { key: 'ArrowUp' });
    expect(value()).toBe(Number(slider.getAttribute('aria-valuemax')));
  });

  it('preserves work when compacting, expanding, and leaving build mode on a phone', () => {
    const view = setup(true);
    fireEvent.change(screen.getByLabelText('Selected tile'), { target: { value: 'Pond' } });
    fireEvent.click(screen.getByRole('button', { name: 'Make build drawer smaller' }));
    expect(screen.getByRole('slider')).toHaveAttribute('aria-valuenow', '260');
    fireEvent.click(screen.getByRole('button', { name: 'Expand build drawer' }));
    expect(screen.getByLabelText('Selected tile')).toHaveValue('Pond');
    view.rerender(<BuildDrawer open={false}><input aria-label="Selected tile" defaultValue="Library" /></BuildDrawer>);
    expect(screen.queryByRole('slider')).toBeNull();
    view.rerender(<BuildDrawer open><input aria-label="Selected tile" defaultValue="Library" /></BuildDrawer>);
    expect(screen.getByLabelText('Selected tile')).toHaveValue('Pond');
  });

  it('has one height on a laptop: no grab line, no Smaller, and work is kept on leaving build mode', () => {
    const view = setup(false);
    expect(screen.queryByRole('slider')).toBeNull();
    expect(screen.queryByRole('button', { name: /build drawer/ })).toBeNull();
    const tray = view.container.querySelector('.resizable-build-tray') as HTMLElement;
    expect(tray.style.getPropertyValue('--build-drawer-height')).toBe('310px');
    expect(tray).not.toHaveClass('is-compact');
    fireEvent.change(screen.getByLabelText('Selected tile'), { target: { value: 'Pond' } });
    view.rerender(<BuildDrawer open={false}><input aria-label="Selected tile" defaultValue="Library" /></BuildDrawer>);
    view.rerender(<BuildDrawer open><input aria-label="Selected tile" defaultValue="Library" /></BuildDrawer>);
    expect(screen.getByLabelText('Selected tile')).toHaveValue('Pond');
  });
});
