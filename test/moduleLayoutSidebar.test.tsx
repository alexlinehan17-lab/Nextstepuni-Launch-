/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 */
import React from 'react';
import { beforeEach, describe, expect, test, vi } from 'vitest';
import { fireEvent, render, screen } from '@testing-library/react';

import { ModuleLayout } from '@/components/ModuleLayout';
import { ModulePositionProvider } from '@/contexts/ModulePositionContext';
import { type ModuleTheme } from '@/types';

vi.mock('@/contexts/NavigationContext', () => ({ useNavigation: () => ({ navigateToStudySession: vi.fn() }), useOptionalNavigation: () => null, useBackStep: () => {} }));

const SectionIcon: React.FC<{ size?: number }> = ({ size = 16 }) => (
  <svg aria-hidden="true" width={size} height={size} />
);

const theme = {
  sidebarModuleText: '',
  sidebarProgressBg: '',
  sidebarProgressShadow: '',
  sidebarActiveBg: '',
  sidebarCompletedBg: '',
  sidebarCompletedBorder: '',
  sidebarActiveBorder: '',
  sidebarActiveText: '',
  sidebarActiveEyebrow: '',
} as ModuleTheme;

describe('module navigation sidebar', () => {
  beforeEach(() => {
    window.scrollTo = vi.fn();
  });

  test('expands the reading area without unmounting lesson content', () => {
    render(
      <ModuleLayout
        moduleNumber="10"
        moduleTitle="Overcoming Illusions of Competence"
        theme={theme}
        sections={[{ id: 'intro', title: 'The Passive Traps', eyebrow: 'Step // 1', icon: SectionIcon }]}
        onBack={vi.fn()}
        progress={{ unlockedSection: 0 }}
        onProgressUpdate={vi.fn()}
      >
        {() => <article>Module content</article>}
      </ModuleLayout>,
    );

    const navigation = screen.getByLabelText('Module navigation');
    expect(screen.getByRole('button', { name: 'Back to modules' })).toHaveAttribute('type', 'button');
    // On a laptop a module opens with its steps hidden (Alex, 29 Nov 2026); the same icon brings them out.
    const open = screen.getByRole('button', { name: 'Expand module navigation' });
    expect(open).toHaveAttribute('aria-expanded', 'false');
    expect(navigation).toHaveAttribute('aria-hidden', 'true');
    fireEvent.click(open);
    const collapse = screen.getByRole('button', { name: 'Collapse module navigation' });
    expect(collapse).toHaveAttribute('aria-expanded', 'true');
    expect(navigation).toHaveAttribute('aria-hidden', 'false');

    fireEvent.click(collapse);

    const expand = screen.getByRole('button', { name: 'Expand module navigation' });
    expect(expand).toHaveAttribute('aria-expanded', 'false');
    expect(navigation).toHaveAttribute('aria-hidden', 'true');
    expect(document.getElementById('module-sidebar-content')).toHaveAttribute('inert');
    expect(screen.getByText('Module content')).toBeInTheDocument();

    fireEvent.click(expand);

    expect(screen.getByRole('button', { name: 'Collapse module navigation' })).toHaveAttribute('aria-expanded', 'true');
    expect(navigation).toHaveAttribute('aria-hidden', 'false');
    expect(document.getElementById('module-sidebar-content')).not.toHaveAttribute('inert');
  });

  test('uses the visible selection order and consistent module terminology', () => {
    render(
      <ModulePositionProvider value={{ displayNumber: '03', position: 3, total: 8 }}>
        <ModuleLayout
          moduleNumber="04"
          moduleTitle="Exam Hall Strategies"
          theme={theme}
          sections={[{ id: 'intro', title: 'Ready', eyebrow: 'Step // 1', icon: SectionIcon }]}
          onBack={vi.fn()}
          progress={{ unlockedSection: 0 }}
          onProgressUpdate={vi.fn()}
        >
          {() => <article>Module content</article>}
        </ModuleLayout>
      </ModulePositionProvider>,
    );

    // The laptop reader names the module once, over its title in the steps column (area 5, board c-read-desk).
    expect(screen.getAllByText('Module 03')).toHaveLength(1);
    expect(screen.queryByText('Module 04')).not.toBeInTheDocument();
    expect(screen.queryByText('Unit 04')).not.toBeInTheDocument();
  });
});
