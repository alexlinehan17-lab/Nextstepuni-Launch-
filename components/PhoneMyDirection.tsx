/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * My Direction on a phone (Alex, 15 Dec 2026, "let's implement and push 1,4,5,6,7"): the quote beside the compass,
 * each idea one box that says where it stands, and the five choices on the sheet the box opens. Laptops and iPads
 * keep MyDirection.tsx's own page; what is stored and when is the same for both.
 */
import { useState } from 'react';
import { ChevronRight } from 'lucide-react';
import { VISION_CARD_ART } from '../northStarData';
import type { DirectionItemState, DirectionProfile } from '../types';
import PageHeader from './ui/PageHeader';
import { TextButton } from './ui/Button';
import { ChoiceGroup } from './ui/Choice';
import { Drawing, StepMarks } from './ui/Drawing';
import { List, PressBox, Row } from './ui/List';
import { Sheet } from './ui/Sheet';
import { ToolArtwork } from './launchpad/ToolMasthead';
import './phone-my-direction.css';

/** How many of the four marks each place has reached. "Not for me" is off the ladder. */
const REACHED: Record<DirectionItemState, number> = {
  curious: 1, exploring: 2, 'serious-option': 3, 'current-target': 4, 'not-for-me': 0,
};

interface Props {
  quote: string;
  loaded: boolean;
  items: DirectionProfile['visionItems'];
  labels: Map<string, { label: string }>;
  states: Array<{ id: DirectionItemState; label: string }>;
  onState: (id: string, state: DirectionItemState) => void;
  onBack: () => void;
  onEditNorthStar: () => void;
  onOpenFutureFinder?: () => void;
  onOpenPointsPassport?: () => void;
}

export default function PhoneMyDirection({ quote, loaded, items, labels, states, onState, onBack, onEditNorthStar, onOpenFutureFinder, onOpenPointsPassport }: Props) {
  // The idea stays named while its sheet slides away, so the sheet never empties on its way out.
  const [idea, setIdea] = useState<string | null>(null);
  const [open, setOpen] = useState(false);
  const shown = items.find(item => item.id === idea);
  const shownCard = idea ? labels.get(idea) : undefined;
  const art = idea ? VISION_CARD_ART[idea] : undefined;
  return (
    <main className="mdp min-h-screen">
      <div className="mdp-bar"><PageHeader onBack={onBack} title="My Direction" /></div>
      <div className="mdp-body" data-loading={loaded ? undefined : ''}>
        <section className="mdp-north" aria-labelledby="md-quote">
          <div className="mdp-words">
            <p className="t-label mdp-label">Your North Star</p>
            <h2 id="md-quote" className="t-name">{quote}</h2>
          </div>
          <Drawing src="/assets/training/north-star-compass.png" maxHeight={122} eager />
        </section>
        <TextButton arrow="forward" onClick={onEditNorthStar}>Edit my direction</TextButton>
        {items.length > 0 && <section className="mdp-vision" aria-labelledby="md-vision-title">
          <h2 id="md-vision-title" className="t-title">A glimpse of what could be.</h2>
          <ul className="mdp-ideas">{items.map(item => {
            const card = labels.get(item.id);
            if (!card) return null;
            const place = states.find(state => state.id === item.state)?.label ?? '';
            const picture = VISION_CARD_ART[item.id];
            return <li key={item.id}>
              <PressBox className="mdp-idea" label={`${card.label}: ${place}. Change`} onPress={() => { setIdea(item.id); setOpen(true); }}>
                <span className="mdp-art">{picture ? <Drawing src={picture} size={68} maxWidth={78} maxHeight={76} /> : null}</span>
                <span className="mdp-idea-words">
                  <span className="t-row">{card.label}</span>
                  <span className="mdp-place"><span className="t-meta">{place}</span><StepMarks reached={REACHED[item.state]} /></span>
                </span>
                <ChevronRight className="mdp-chev" size={20} strokeWidth={1.75} aria-hidden="true" />
              </PressBox>
            </li>;
          })}</ul>
        </section>}
        {(onOpenFutureFinder || onOpenPointsPassport) && <section className="mdp-next" aria-labelledby="md-next-title">
          <h2 id="md-next-title" className="t-heading">Next moves</h2>
          <List boxed>
            {onOpenFutureFinder ? <Row key="finder" title="Explore fitting routes" meta="Future Finder" onPress={onOpenFutureFinder}
              art={<ToolArtwork tool="future-finder-revamped" fit={{ size: 36, maxHeight: 38 }} />} /> : null}
            {onOpenPointsPassport ? <Row key="passport" title="Check what is within reach" meta="Points Passport" onPress={onOpenPointsPassport}
              art={<ToolArtwork tool="points-passport" fit={{ size: 36, maxHeight: 38 }} />} /> : null}
          </List>
        </section>}
      </div>
      <Sheet open={open && Boolean(shown && shownCard)} onClose={() => setOpen(false)} title={shownCard?.label ?? ''} hideTitle className="mdp-sheet">
        {art ? <div className="mdp-sheet-art"><Drawing src={art} size={114} maxHeight={122} eager /></div> : null}
        <p className="t-title mdp-sheet-name" aria-hidden="true">{shownCard?.label}</p>
        {shown ? <ChoiceGroup kind="one" legend="How do you feel about this one today?" value={shown.state}
          options={states.map(state => ({ value: state.id, label: state.label }))} onChange={state => onState(shown.id, state)} /> : null}
      </Sheet>
    </main>
  );
}
