/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 */

import React, { useMemo, useState } from 'react';
import { MotionDiv } from './Motion';
import { Check, Lock, ChevronDown } from 'lucide-react';
import { Sheet } from './ui/Sheet';
import HorizontalTabs from './ui/HorizontalTabs';
import './study-passport.css';
import { type CategoryType } from './KnowledgeTree';
import { type CourseData } from './Library';

type UserProgress = {
  [moduleId: string]: { unlockedSection: number };
};

interface StudyPassportModalProps {
  isOpen: boolean;
  onClose: () => void;
  userProgress: UserProgress;
  allCourses: CourseData[];
  categoryTitles: Record<CategoryType, string>;
  onSelectModule?: (moduleId: string) => void;
}

// Category display order and stamp colors (literal Tailwind classes for CDN)
const CATEGORY_ORDER: { key: CategoryType; stampBg: string; stampRing: string }[] = [
  { key: 'architecture-mindset', stampBg: 'bg-blue-500', stampRing: 'ring-blue-500/30' },
  { key: 'science-growth', stampBg: 'bg-amber-500', stampRing: 'ring-amber-500/30' },
  { key: 'learning-cheat-codes', stampBg: 'bg-teal-500', stampRing: 'ring-teal-500/30' },
  { key: 'subject-specific-science', stampBg: 'bg-slate-500', stampRing: 'ring-slate-500/30' },
  { key: 'exam-zone', stampBg: 'bg-red-500', stampRing: 'ring-red-500/30' },
];

const StudyPassportModal: React.FC<StudyPassportModalProps> = ({
  isOpen,
  onClose,
  userProgress,
  allCourses,
  categoryTitles,
  onSelectModule,
}) => {
  const [filter, setFilter] = useState<'all' | 'remaining' | 'complete'>('all');
  const [openCategories, setOpenCategories] = useState<Set<CategoryType>>(() => new Set(['architecture-mindset']));
  const totalModules = allCourses.length;
  const completedModules = allCourses.filter(course => {
    const progress = userProgress[course.id];
    return progress && progress.unlockedSection >= course.sectionsCount;
  }).length;
  const titleCounts = useMemo(() => {
    const counts = new Map<string, number>();
    allCourses.forEach(course => counts.set(course.title, (counts.get(course.title) ?? 0) + 1));
    return counts;
  }, [allCourses]);

  const toggleCategory = (category: CategoryType) => {
    setOpenCategories(current => {
      const next = new Set(current);
      if (next.has(category)) next.delete(category);
      else next.add(category);
      return next;
    });
  };

  // The shared Sheet (area 15, 2 Dec 2026): from the bottom on a phone, a centred dialog on a laptop, Close at the top
  // left, the title in the one typeface with its count under it; the system's thin bar for the count; the selection
  // bar for All / Remaining / Complete. The stamps keep their own colours and marks.
  const filters = [
    { value: 'all', label: 'All' },
    { value: 'remaining', label: 'Remaining' },
    { value: 'complete', label: 'Complete' },
  ] as const;
  return (
    <Sheet open={isOpen} onClose={onClose} title="Study Passport" className="spp-sheet"
      meta={<><span className="spp-count">{completedModules}</span>{' '}of {totalModules} stamps collected</>}>
      <div className="spp-top">
        <span className="spp-bar" aria-hidden="true">
          <MotionDiv
            className="spp-bar-fill"
            initial={{ width: 0 }}
            animate={{ width: `${totalModules > 0 ? (completedModules / totalModules) * 100 : 0}%` }}
            transition={{ duration: 1, delay: 0.3, ease: 'easeOut' }}
          />
        </span>
        <HorizontalTabs<typeof filter> variant="pill" fill label="Filter passport stamps" value={filter} options={filters} onChange={setFilter} />
      </div>

      {/* Stamp grid by category */}
      <div className="spp-worlds">
        {CATEGORY_ORDER.map(({ key, stampBg, stampRing }) => {
          const categoryCourses = allCourses.filter(c => c.category === key);
          if (categoryCourses.length === 0) return null;

          const categoryComplete = categoryCourses.filter(c => {
            const p = userProgress[c.id];
            return p && p.unlockedSection >= c.sectionsCount;
          }).length;
          const visibleCourses = categoryCourses.filter(course => {
            const progress = userProgress[course.id];
            const complete = Boolean(progress && progress.unlockedSection >= course.sectionsCount);
            return filter === 'all' || (filter === 'complete' ? complete : !complete);
          });
          const isExpanded = openCategories.has(key);

          return (
            <div key={key}>
              <button type="button" onClick={() => toggleCategory(key)} aria-expanded={isExpanded} className="ui-part spp-world">
                <h3 className="t-label spp-world-name">{categoryTitles[key]}</h3>
                <span className="t-readout spp-world-count">
                  {categoryComplete}/{categoryCourses.length}
                  <ChevronDown size={16} strokeWidth={2} className="spp-chev" data-open={isExpanded || undefined} aria-hidden="true" />
                </span>
              </button>
              {isExpanded && (visibleCourses.length > 0 ? <div className="spp-grid">
                {visibleCourses.map((course, i) => {
                  const progress = userProgress[course.id];
                  const isComplete = progress && progress.unlockedSection >= course.sectionsCount;
                  const displayTitle = (titleCounts.get(course.title) ?? 0) > 1 && course.subtitle
                    ? `${course.title} · ${course.subtitle}`
                    : course.title;

                  return (
                    <MotionDiv
                      key={course.id}
                      initial={{ opacity: 0, scale: 0.5 }}
                      animate={{ opacity: 1, scale: 1 }}
                      transition={{ duration: 0.3, delay: i * 0.03 }}
                      className="min-w-0"
                    >
                      <button type="button" onClick={() => { onClose(); onSelectModule?.(course.id); }}
                        aria-label={`Open ${displayTitle}`} className="ui-part spp-stamp" data-complete={isComplete || undefined}>
                        <span
                          className={`spp-stamp-mark ${isComplete ? `${stampBg} text-white ring-4 ${stampRing}` : ''}`}
                          title={displayTitle}
                        >
                          {isComplete ? <Check size={18} strokeWidth={2.5} /> : <Lock size={12} />}
                        </span>
                        <span className="spp-stamp-name">{displayTitle}</span>
                      </button>
                    </MotionDiv>
                  );
                })}
              </div> : <p className="t-meta spp-none">No {filter === 'complete' ? 'completed' : 'remaining'} stamps in this world.</p>)}
            </div>
          );
        })}
      </div>
    </Sheet>
  );
};

export default StudyPassportModal;
