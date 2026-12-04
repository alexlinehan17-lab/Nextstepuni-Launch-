import React, { useState } from 'react';
import { Sheet } from './ui/Sheet';
import { Button } from './ui/Button';
import StarCrewArtwork from './StarCrewArtwork';
import { useLoadingCrew } from '../contexts/LoadingCrewContext';
import { resolveLoadingCrew } from '../utils/loadingCrew';
import { getPersonalStarCrew } from '../data/personalStarCrew';
import './streak-celebration.css';

interface StreakCelebrationProps {
  streakCount: number;
  isOpen: boolean;
  onDismiss: () => void;
  weekDays: boolean[];
  /** The student's chosen avatar, for their own Star Crew character (as the loading screen chooses it).
   *  Optional: without it the loading screen's choice from LoadingCrewContext, or one member of the crew. */
  avatar?: string;
}

const MILESTONE_MESSAGES: Record<number, string> = {
  3: "Three days in. You're building something.",
  7: "A full week. That's not luck — that's discipline.",
  14: 'Two weeks strong. The routine is beginning to hold.',
  21: 'Three weeks. Showing up is becoming part of how you work.',
  30: "A month. You're not the same student you were 30 days ago.",
  50: 'Fifty days. This is a serious body of work.',
  100: 'One hundred days. Extraordinary consistency.',
};

const DAY_LABELS = ['M', 'T', 'W', 'T', 'F', 'S', 'S'];

/** The streak celebration on the shared Sheet, built as the milestone celebration Alex approved on 29 Nov 2026
 *  (PaperTrail/MilestoneCelebration): from the bottom on a phone with its handle, a centred dialog on a laptop; the
 *  student's own Star Crew character bare; a small capitals label; the number large in the one typeface with its
 *  words; the line; this week's days, a kept day marked done as the system marks done (a green disc with a white
 *  tick), the others a hairline ring; "Keep going" the one charcoal main button. Keep going, Escape, the dimmed page
 *  and a swipe down all dismiss it. */
const StreakCelebration: React.FC<StreakCelebrationProps> = ({ streakCount, isOpen, onDismiss, weekDays, avatar }) => {
  const crewContext = useLoadingCrew();
  const [localDraw] = useState(Math.random);
  const crew = resolveLoadingCrew('personal', avatar || crewContext?.avatar, crewContext?.draw ?? localDraw);
  // If its drawing cannot load, another member of the crew, as on the loading screen.
  const spare = getPersonalStarCrew(crew.id === 'star-crew:skater' ? 'star-crew:maker' : 'star-crew:skater')!;

  return (
    <Sheet open={isOpen} bare grab title={`${streakCount}-day streak`} onClose={onDismiss} className="streak-cele"
      footer={<Button kind="main" size="lg" block arrow="forward" onClick={onDismiss}>Keep going</Button>}>
      <StarCrewArtwork artwork={crew} className="streak-cele-crew" loading="eager" transparentBackground
        fallback={<StarCrewArtwork artwork={spare} className="streak-cele-crew" loading="eager" transparentBackground fallback={null} />} />
      <p className="t-label streak-cele-label">Streak milestone</p>
      <h2 className="t-title streak-cele-title"><span className="t-number-xl streak-cele-count">{streakCount}</span> days, one line of effort.</h2>
      <p className="t-sub">{MILESTONE_MESSAGES[streakCount] ?? `${streakCount} days. Keep the momentum going.`}</p>
      <ol className="streak-cele-week">
        {DAY_LABELS.map((day, index) => (
          <li key={`${day}-${index}`} className="streak-cele-day" data-kept={weekDays[index] ? 'true' : undefined}>
            <span className="streak-cele-mark" aria-hidden="true">
              {weekDays[index] ? <svg viewBox="0 0 12 12" focusable="false"><path d="M2.5 6.2l2.4 2.4 4.6-5" /></svg> : null}
            </span>
            <span className="streak-cele-letter">{day}</span>
          </li>
        ))}
      </ol>
    </Sheet>
  );
};

export default StreakCelebration;
