import React from 'react';
import { afterEach, describe, expect, it, vi } from 'vitest';
import { cleanup, fireEvent, render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { SchoolPreview } from '../components/landing/sections/SchoolPreview';
import { BIOLOGY_TOPICS } from '../components/landing/glass/AtlasGlass';
import { MarkBankExample } from '../components/landing/sections/MarkBankExample';
import { ResearchExample } from '../components/landing/sections/ResearchExample';
import PassportGlass from '../components/landing/glass/PassportGlass';
import FutureFinderGlass from '../components/landing/glass/FutureFinderGlass';
import FutureFinderRevamped from '../components/FutureFinderRevamped';
import { DEMO_PROFILE, DemoStudentContext, useDemoStudent } from '../components/landing/glass/demoProfile';
import { DEMO_STUDENT_UID } from '../data/devStudent';
import LockedButton from '../components/ui/LockedButton';
import CAOPointsSimulator from '../components/CAOPointsSimulator';

const state = vi.hoisted(() => ({ rawProgressDoc: {}, mocks: [], futureFinderPicks: [] }));
vi.mock('../contexts/ProgressContext', () => ({ useOptionalProgress: () => null,
  ProgressProvider: ({children}: React.PropsWithChildren) => children,
  useProgress: () => ({rawProgressDoc: state.rawProgressDoc, updateDemoProgress: vi.fn()}),
}));
vi.mock('../contexts/InnovationDataContext', () => ({
  InnovationDataProvider: ({children}: React.PropsWithChildren) => children,
  useInnovationData: () => ({mockResults:{isLoaded:true,mocks:state.mocks},futureFinderPicks:state.futureFinderPicks}),
}));
afterEach(() => { cleanup(); localStorage.clear(); });

describe('Landing interactions', () => {
  it('opens the matching Atlas topic for every school preview choice', () => {
    const { rerender } = render(<SchoolPreview guidance={false} dark={false} />);
    const { ecology, inheritance, enzymes } = BIOLOGY_TOPICS;
    for (const { id, label } of [ecology, inheritance, enzymes]) {
      fireEvent.click(screen.getByRole('button', { name: label }));
      expect(screen.getByRole('heading', { name: label })).toBeVisible();
      const link = screen.getByRole('link', { name: 'Practise ' + label + ' in Topic Atlas' });
      expect(link).toHaveAttribute('href', '/tools/topic-atlas?light&mode=' + id);
    }
    rerender(<SchoolPreview guidance dark />);
    expect(screen.getAllByRole('button')).toHaveLength(3);
    expect(screen.getByRole('link')).toHaveAttribute('href', '/tools/future-finder');
  });

  it('keeps the answer in place, scores each marking point once and retries only missed or uncertain questions', async () => {
    const user = userEvent.setup();
    render(<MarkBankExample />);
    for (const [i, rating] of ['Got it', 'Shaky', 'Missed it'].entries()) {
      const field = screen.getByRole('textbox');
      expect(field).toHaveValue('');
      expect(screen.queryByRole('checkbox')).toBeNull();
      await user.type(field, 'My answer');
      await user.click(screen.getByText('Reveal the marking scheme'));
      expect(field).toHaveValue('My answer');
      expect(field).toHaveAttribute('readonly');
      const next = screen.getByText(i === 2 ? 'See my results' : 'Next question');
      expect(next).toBeDisabled();
      if (i !== 2) {
        await user.click(screen.getByRole('checkbox'));
        expect(screen.getByText('3 / 3')).toBeInTheDocument();
      }
      await user.click(screen.getByText(rating));
      await user.click(next);
    }
    expect(screen.getByText('6 out of 9 marks')).toBeInTheDocument();
    await user.click(screen.getByText('Practise again (2)'));
    expect(screen.getByText('1 of 2')).toBeInTheDocument();
    expect(screen.getByText(/term producer/)).toHaveFocus();
  });

  it('shows the evidence and proposed trial for each tool with links to Nextstepuni research', async () => {
    const user = userEvent.setup();
    render(<ResearchExample />);
    expect(screen.getByText('61%')).toBeInTheDocument();
    await user.click(screen.getByText('After 5 minutes'));
    expect(screen.getByText('71%')).toBeInTheDocument();
    await user.click(screen.getByText('Planner'));
    expect(screen.getByText('Why come back to a topic?')).toBeInTheDocument();
    await user.click(screen.getByText('Future Finder'));
    expect(screen.getByText('Why start with interests?')).toBeInTheDocument();
    expect(screen.getByText('Proposed student trial')).toBeInTheDocument();
    expect(screen.getByText('Explore our research')).toHaveAttribute('href', '/research');
    expect(screen.getByText(/Around the corner/).closest('a')).toHaveAttribute('href', '/research/around-the-corner');
  });

  it('gives keyboard lock feedback without running the action', async () => {
    const action = vi.fn();
    const user = userEvent.setup();
    render(<LockedButton locked onClick={action}>Chemistry — available in the app</LockedButton>);
    await user.tab();
    await user.keyboard('{Enter}');
    expect(action).not.toHaveBeenCalled();
    expect(screen.getByRole('button')).toHaveClass('locked-control-shake');
    await user.keyboard(' ');
    expect(action).not.toHaveBeenCalled();
  });

  it('edits local sample grades and opens the explorer directly with Overview locked', async () => {
    render(<PassportGlass active sub="" />);
    const current = await screen.findByRole('combobox', {name:'Biology current grade'});
    expect(screen.getByRole('combobox', {name:'English current grade'})).toBeDisabled();
    expect(screen.getByRole('button', {name:/Points Passport sections/i})).toHaveTextContent('1 of 2');
    const initialGrade = DEMO_PROFILE.subjects.find(s => s.subjectName === 'Biology')!.currentGrade;
    fireEvent.change(current, {target:{value:'H2'}});
    expect(current).toHaveValue('H2');
    expect(screen.getByText('444')).toBeInTheDocument();
    fireEvent.change(screen.getByRole('combobox',{name:'Mathematics target grade'}), {target:{value:'H1'}});
    expect(screen.getByText('543')).toBeInTheDocument();
    expect(DEMO_PROFILE.subjects.find(s => s.subjectName === 'Biology')!.currentGrade).toBe(initialGrade);
    fireEvent.click(screen.getByRole('button', {name:'Explore What If?'}));
    // Area 7a: inside Points Passport, What if? opens straight to the grades (the board): one
    // number pinned over a ruler of grades per subject, and no second tab bar to lock.
    expect(await screen.findByText('Tap a grade to try it')).toBeInTheDocument();
    expect(screen.queryByRole('tablist', {name:'Points simulator view'})).not.toBeInTheDocument();
    expect(screen.getByRole('radiogroup', {name:'Biology grade'})).toBeInTheDocument();
    expect(screen.queryByRole('radiogroup', {name:'English grade'})).not.toBeInTheDocument();
    fireEvent.click(screen.getByRole('button',{name:'Edit subjects'}));
    expect(await screen.findByRole('combobox',{name:'Biology current grade'})).toHaveValue('H2');
  });

  it('keeps the visitor’s Maths target across tools until they leave the demo', async () => {
    function Demo({ finder }: { finder: boolean }) {
      const student = useDemoStudent();
      return (
        <DemoStudentContext.Provider value={student}>
          {finder ? <FutureFinderGlass active sub="" /> : <PassportGlass active sub="" />}
        </DemoStudentContext.Provider>
      );
    }
    const view = render(<Demo finder={false} />);
    const target = () => screen.findByRole('combobox', {name:'Mathematics target grade'});
    fireEvent.change(await target(), {target:{value:'H1'}});
    view.rerender(<Demo finder />);
    expect(await screen.findByText('543')).toBeInTheDocument();
    view.rerender(<Demo finder={false} />);
    expect(await target()).toHaveValue('H1');
    view.unmount();
    render(<Demo finder={false} />);
    expect(await target()).toHaveValue('H3');
  });

  it('keeps the standalone simulator Overview available', () => {
    render(<CAOPointsSimulator profile={DEMO_PROFILE} onOpenSettings={() => undefined} />);
    expect(screen.getByRole('tab',{name:'Overview'})).toHaveAttribute('aria-selected','true');
    fireEvent.click(screen.getByRole('tab',{name:'What-If Explorer'}));
    fireEvent.click(screen.getByRole('tab',{name:'Overview'}));
    expect(screen.getByRole('tab',{name:'Overview'})).toHaveAttribute('aria-selected','true');
  });

  it('shows results-only on the landing page but retains restart in the full app', async () => {
    const view = render(<FutureFinderGlass active sub="" />);
    await screen.findByRole('heading',{name:/^A few directions/});
    expect(screen.queryByRole('button',{name:'Start again'})).not.toBeInTheDocument();
    expect(screen.getByRole('button',{name:'How this works'})).toBeInTheDocument();
    view.unmount();
    render(<FutureFinderRevamped uid={DEMO_STUDENT_UID} profile={DEMO_PROFILE} />);
    expect(await screen.findByRole('button',{name:'Start again'})).toBeInTheDocument();
  });
});
