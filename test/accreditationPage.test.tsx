import React from 'react';
import { fireEvent, render, screen } from '@testing-library/react';
import { describe, expect, test, vi } from 'vitest';
import AccreditationPage from '@/components/AccreditationPage';

describe('References page', () => {
  test('presents the evidence library with reviewed source detail', () => {
    const openModule = vi.fn();
    render(<AccreditationPage onBack={vi.fn()} onOpenModule={openModule} />);

    expect(screen.getByRole('heading', { name: /The evidence behind\s*every research-led module\./i })).toBeInTheDocument();
    expect(screen.getByRole('tablist', { name: 'Evidence collections' })).toBeInTheDocument();
    expect(screen.getByRole('heading', { name: "The Driver's Manual", level: 2 })).toBeInTheDocument();
    expect(screen.getByRole('region', { name: 'Module evidence' })).toBeInTheDocument();
    expect(screen.getAllByText('Peer-reviewed').length).toBeGreaterThan(0);
    expect(screen.getByRole('link', { name: /Open DOI record for Possible selves/i })).toHaveAttribute(
      'href',
      'https://doi.org/10.1037/0003-066x.41.9.954',
    );

    fireEvent.click(screen.getByRole('button', { name: /Open the The Driver's Manual module/i }));
    expect(openModule).toHaveBeenCalledWith('agency-protocol');
  });

  test('filters the module index and automatically updates the selected evidence record', () => {
    render(<AccreditationPage onBack={vi.fn()} />);

    fireEvent.change(screen.getByRole('textbox', { name: 'Search modules' }), {
      target: { value: 'Science of Hope' },
    });

    expect(screen.queryByRole('button', { name: "The Driver's Manual, 6 verified sources" })).not.toBeInTheDocument();
    expect(screen.getByRole('button', { name: 'The Science of Hope, 5 verified sources' })).toBeInTheDocument();
    expect(screen.getByRole('heading', { name: 'The Science of Hope', level: 2 })).toBeInTheDocument();
    expect(screen.getByText('Numbered exactly as the citations inside this module.')).toBeInTheDocument();
  });

  test('does not leave an unrelated evidence record visible when nothing matches', () => {
    render(<AccreditationPage onBack={vi.fn()} />);

    fireEvent.change(screen.getByRole('textbox', { name: 'Search modules' }), {
      target: { value: 'a module that does not exist' },
    });

    expect(screen.getByText('No modules found')).toBeInTheDocument();
    expect(screen.getByRole('heading', { name: 'No evidence record found' })).toBeInTheDocument();
    expect(screen.queryByRole('heading', { name: "The Driver's Manual", level: 2 })).not.toBeInTheDocument();
  });

  test('switches evidence collections and exposes official source records', () => {
    render(<AccreditationPage onBack={vi.fn()} />);

    const examTab = screen.getByRole('tab', { name: 'Exam' });
    fireEvent.click(examTab);

    expect(examTab).toHaveAttribute('aria-selected', 'true');
    expect(screen.getByRole('heading', { name: 'The Points Playbook', level: 2 })).toBeInTheDocument();
    expect(screen.getAllByText('Official source').length).toBeGreaterThan(0);
    expect(screen.getAllByRole('link', { name: /Open official source/i }).length).toBeGreaterThan(0);

    fireEvent.click(screen.getByRole('button', { name: 'Previous The Context Effect' }));
    expect(screen.getByRole('tab', { name: 'Learning' })).toHaveAttribute('aria-selected', 'true');
    expect(screen.getByRole('heading', { name: 'The Context Effect', level: 2 })).toBeInTheDocument();
  });

  test('moves between evidence collection tabs with the keyboard', () => {
    render(<AccreditationPage onBack={vi.fn()} />);

    const allModulesTab = screen.getByRole('tab', { name: 'All modules' });
    allModulesTab.focus();
    fireEvent.keyDown(allModulesTab, { key: 'ArrowRight' });

    const mindsetTab = screen.getByRole('tab', { name: 'Mindset' });
    expect(mindsetTab).toHaveAttribute('aria-selected', 'true');
    expect(mindsetTab).toHaveFocus();
    expect(screen.getByRole('heading', { name: "The Driver's Manual", level: 2 })).toBeInTheDocument();

    fireEvent.keyDown(mindsetTab, { key: 'End' });
    const examTab = screen.getByRole('tab', { name: 'Exam' });
    expect(examTab).toHaveAttribute('aria-selected', 'true');
    expect(examTab).toHaveFocus();
    expect(screen.getByRole('heading', { name: 'The Points Playbook', level: 2 })).toBeInTheDocument();
  });

  test('returns to the module index before leaving on a small screen', () => {
    const originalWidth = window.innerWidth;
    const onBack = vi.fn();
    Object.defineProperty(window, 'innerWidth', { configurable: true, value: 390 });

    try {
      render(<AccreditationPage onBack={onBack} />);
      fireEvent.click(screen.getByRole('button', { name: 'The Science of Hope, 5 verified sources' }));

      fireEvent.click(screen.getByRole('button', { name: 'Back to references' }));
      expect(onBack).not.toHaveBeenCalled();

      // Back returns to the screen you came from (area 0, the frame), so it is named "Back", not "Back to home".
      fireEvent.click(screen.getByRole('button', { name: 'Back' }));
      expect(onBack).toHaveBeenCalledTimes(1);
    } finally {
      Object.defineProperty(window, 'innerWidth', { configurable: true, value: originalWidth });
    }
  });

  // One at a time, the page's scroll follows the step. A module opened wherever the list had been scrolled to,
  // part of the way down, and Back lost the place in the list (seen in the iPhone app, 4 Dec 2026).
  test('on a small screen a module opens at its top, and Back to references returns to the place in the list', () => {
    const originalWidth = window.innerWidth;
    const hadScrollY = Object.getOwnPropertyDescriptor(window, 'scrollY');
    const scrollTo = vi.spyOn(window, 'scrollTo').mockImplementation(() => {});
    Object.defineProperty(window, 'innerWidth', { configurable: true, value: 390 });
    Object.defineProperty(window, 'scrollY', { configurable: true, value: 1240 });

    try {
      render(<AccreditationPage onBack={vi.fn()} />);
      expect(scrollTo).not.toHaveBeenCalled();

      fireEvent.click(screen.getByRole('button', { name: 'The Science of Hope, 5 verified sources' }));
      expect(scrollTo).toHaveBeenLastCalledWith(0, 0);

      // Reading down the module, then on to the next one with the module's own Next: it opens at its top too.
      Object.defineProperty(window, 'scrollY', { configurable: true, value: 2000 });
      const steps = screen.getByRole('region', { name: 'Module evidence' }).querySelectorAll('nav button');
      fireEvent.click(steps[steps.length - 1]);
      expect(scrollTo).toHaveBeenCalledTimes(2);
      expect(scrollTo).toHaveBeenLastCalledWith(0, 0);

      fireEvent.click(screen.getByRole('button', { name: 'Back to references' }));
      expect(scrollTo).toHaveBeenLastCalledWith(0, 1240);
    } finally {
      scrollTo.mockRestore();
      Object.defineProperty(window, 'innerWidth', { configurable: true, value: originalWidth });
      if (hadScrollY) Object.defineProperty(window, 'scrollY', hadScrollY);
      else delete (window as { scrollY?: number }).scrollY;
    }
  });

  test('a laptop keeps the list beside the module and never moves the page when a module is chosen', () => {
    const scrollTo = vi.spyOn(window, 'scrollTo').mockImplementation(() => {});
    try {
      render(<AccreditationPage onBack={vi.fn()} />);
      fireEvent.click(screen.getByRole('button', { name: 'The Science of Hope, 5 verified sources' }));
      expect(scrollTo).not.toHaveBeenCalled();
    } finally {
      scrollTo.mockRestore();
    }
  });

  // An iPad (a phone-design device, hooks/useMobileAppDesign.ts) is 768 wide or more beside the side menu, yet
  // draws the phone's version: the list, then a module's detail with "Back to references". Its laptop layout,
  // chosen by window width, was squeezed into the iPad's column ("The D…", area 16, 4 Dec 2026).
  test('an iPad 820 wide draws the phone version: the list, then the module with Back to references', () => {
    const originalWidth = window.innerWidth;
    const onBack = vi.fn();
    Object.defineProperty(window, 'innerWidth', { configurable: true, value: 820 });
    const userAgent = vi.spyOn(navigator, 'userAgent', 'get').mockReturnValue('Mozilla/5.0 (iPad; CPU OS 17_0 like Mac OS X)');

    try {
      const { container } = render(<AccreditationPage onBack={onBack} />);
      // No laptop class (md:, lg:) is left to switch on by width.
      expect(container.innerHTML).not.toMatch(/\b(md|lg):/);
      expect(screen.getByRole('region', { name: 'Module evidence' })).toHaveClass('hidden');

      fireEvent.click(screen.getByRole('button', { name: 'The Science of Hope, 5 verified sources' }));
      expect(screen.getByRole('region', { name: 'Module evidence' })).not.toHaveClass('hidden');
      expect(screen.getByRole('heading', { name: 'The Science of Hope', level: 2 })).toBeInTheDocument();

      fireEvent.click(screen.getByRole('button', { name: 'Back to references' }));
      expect(onBack).not.toHaveBeenCalled();
      expect(screen.getByRole('region', { name: 'Module evidence' })).toHaveClass('hidden');
    } finally {
      userAgent.mockRestore();
      Object.defineProperty(window, 'innerWidth', { configurable: true, value: originalWidth });
    }
  });

  test('a laptop window 820 wide keeps the list beside the module, and its one Back leaves', () => {
    const originalWidth = window.innerWidth;
    const onBack = vi.fn();
    Object.defineProperty(window, 'innerWidth', { configurable: true, value: 820 });

    try {
      const { container } = render(<AccreditationPage onBack={onBack} />);
      expect(container.innerHTML).toMatch(/md:grid-cols-12/);
      fireEvent.click(screen.getByRole('button', { name: 'The Science of Hope, 5 verified sources' }));
      fireEvent.click(screen.getByRole('button', { name: 'Back' }));
      expect(onBack).toHaveBeenCalledTimes(1);
    } finally {
      Object.defineProperty(window, 'innerWidth', { configurable: true, value: originalWidth });
    }
  });

  // The chosen module is kept in view inside the list's own scroller. scrollIntoView would move the page too:
  // in the iPhone app the page opened part of the way down, its headline off the top (4 Dec 2026).
  test('choosing a module moves the list only, never the page', () => {
    const scrollIntoView = vi.fn();
    const had = Object.getOwnPropertyDescriptor(Element.prototype, 'scrollIntoView');
    Object.defineProperty(Element.prototype, 'scrollIntoView', { configurable: true, writable: true, value: scrollIntoView });
    const box = (top: number, bottom: number) => ({ top, bottom, left: 0, right: 0, width: 0, height: bottom - top, x: 0, y: top, toJSON: () => ({}) });
    const rects = vi.spyOn(Element.prototype, 'getBoundingClientRect').mockImplementation(function (this: Element) {
      // The list shows 0 to 300; the chosen row sits below its fold, at 420 to 480.
      return this instanceof HTMLButtonElement && this.getAttribute('aria-current') === 'true' ? box(420, 480) : box(0, 300);
    });

    try {
      render(<AccreditationPage onBack={vi.fn()} />);
      const chosen = document.querySelector('button[aria-current="true"]');
      expect(chosen).not.toBeNull();
      const list = chosen!.closest('.overflow-y-auto') as HTMLElement;
      expect(scrollIntoView).not.toHaveBeenCalled();
      expect(list.scrollTop).toBe(180);
    } finally {
      rects.mockRestore();
      if (had) Object.defineProperty(Element.prototype, 'scrollIntoView', had);
      else delete (Element.prototype as { scrollIntoView?: unknown }).scrollIntoView;
    }
  });
});
