import React from 'react';
import { ChevronRight, Lock } from 'lucide-react';
import { type ToolIconKey } from '../ToolIconBlob';
import { ToolArtwork } from './ToolMasthead';
import { PressBox } from '../ui/List';
import './catalogue.css';

interface LaunchpadToolCardProps {
  tool: ToolIconKey;
  title: string;
  description: string;
  locked: boolean;
  lockedReason?: string;
  pending: boolean;
  recommendation?: string;
  onClick: () => void;
}
/** What a press on a tool does, for a screen reader: the same words on every device. */
export function toolDoorLabel({ title, locked, pending, lockedReason }: Pick<LaunchpadToolCardProps, 'title' | 'locked' | 'pending' | 'lockedReason'>): string {
  if (locked && lockedReason && !pending) return `About ${title}, ${lockedReason}`;
  return pending ? `Loading profile for ${title}` : locked ? `Set up profile to unlock ${title}` : `Open ${title}`;
}

/** One tool on the Launchpad (boards c-launch-header, r5-launchpad): its drawing, its name with the
 *  chevron and its own line. A row on a phone; a box you press, three a row, on a laptop. */
export default function LaunchpadToolCard({ tool, title, description, locked, lockedReason, pending, recommendation, onClick }: LaunchpadToolCardProps) {
  return <PressBox data-sound={lockedReason && locked ? 'blocked' : undefined} className={`lp7-tool${locked ? ' lp7-tool--locked' : ''}`} label={toolDoorLabel({ title, locked, pending, lockedReason })} disabled={pending} onPress={onClick}>
    <ToolArtwork tool={tool} className="lp7-tool-art" />
    <span className="lp7-tool-name"><h3 className="lp7-tool-title">{title}</h3><ChevronRight className="ui-icon lp7-tool-chev" width={20} height={20} strokeWidth={1.75} aria-hidden="true" focusable="false" /></span>
    <span className="lp7-tool-line">{description}</span>
    {(locked || pending) && <span className="lp7-tool-meta">{locked && <Lock width={16} height={16} strokeWidth={2} aria-hidden="true" />}{pending ? 'Checking your profile…' : lockedReason ?? 'Add your subjects to unlock'}</span>}
    {recommendation && <span className="lp7-tool-meta">Recommended by {recommendation}</span>}
  </PressBox>;
}
