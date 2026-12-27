import { queueTopicStudy, queueTopicPractice } from '../utils/topicLaunch';
import { CircleHelp } from 'lucide-react';
import { COLORS } from '../design/tokens';

/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
*/

import React, { useState, useEffect, useCallback, useRef, lazy, Suspense } from 'react';
import { useToast } from './Toast';
import { AnimatePresence } from 'framer-motion';
import { MotionDiv } from './Motion';
import { FileSearch,
    Compass, Target,
    CalendarDays, Calculator, GitBranch,
    Map, Milestone, Highlighter, Users, Sunrise, Mic, Stamp, Images, ListChecks, SpellCheck, FolderCheck, Waypoints, Headphones, Search
} from 'lucide-react';
import { doc, setDoc, getDoc, deleteField } from 'firebase/firestore';
import { saveInBackground } from '../utils/firestoreWrite';
import { db } from '../firebase';
import { type StudentSubjectProfile, type TimetableCompletions, type TimetableStreak, type YearGroup } from './subjectData';
import { type SchoolEvent } from './gc/GCKeyEvents';
import { computeStreak } from './timetableAlgorithm';
import { type StudyReflection, type PointsData, type CosmeticUnlocks, type EarnedRest, type UserSettings } from '../types';
import SubjectOnboarding from './SubjectOnboarding';
import { LoadingSpinner } from './LoadingSpinner';
import { getToolLoadingLabel } from '../utils/loadingLabels';
// Tool components are code-split: each loads its own chunk only when the
// student opens it (rendered inside <Suspense> below). This keeps the
// InnovationZone shell light and, crucially, defers the heavy Three.js
// bundle (pulled in only by AcademicJourneyGame) until the Journey is
// actually opened, instead of at zone boot. (audit M21)
const SpacedRepetitionTimetable = lazy(() => import('./SpacedRepetitionTimetable'));
const WarRoom = lazy(() => import('./WarRoom'));
const ComebackEngine = lazy(() => import('./ComebackEngineV2'));
const FutureFinder = lazy(() => import('./FutureFinder'));
const FutureFinderRevamped = lazy(() => import('./FutureFinderRevamped'));
const CollegeCompass = lazy(() => import('./CollegeCompass'));
const PointsPassport = lazy(() => import('./PointsPassport'));
const CatchUpLane = lazy(() => import('./CatchUpLane'));
const CommandWordReflex = lazy(() => import('./CommandWordReflex'));
const PaperTrail = lazy(() => import('./PaperTrail'));
const MarkBank = lazy(loadMarkBank);
const DiagramVault = lazy(() => import('./DiagramVault/DiagramVault'));
const AnswerArchitect = lazy(() => import('./AnswerArchitect/AnswerArchitect'));
const DefinitionDrill = lazy(() => import('./DefinitionDrill/DefinitionDrill'));
const CourseworkStudio = lazy(() => import('./CourseworkStudio/CourseworkStudio'));
const HowTheyDidIt = lazy(() => import('./HowTheyDidIt'));
const YourPossibleLife = lazy(() => import('./YourPossibleLife'));
const OralExamTrainer = lazy(() => import('./OralExamTrainer'));
const ExaminersChair = lazy(() => import('./ExaminersChair'));
import { InnovationDataProvider } from '../contexts/InnovationDataContext';
import { loadMarkBank } from './viewLoaders';
import { JUNIOR_RELEASED_SUBJECT_IDS, juniorToolOpen, toolClosedForCycle } from './MarkBank/juniorRelease';
import { getNotifications } from './gc/gcNotifications';
// ReflectionModal import removed — "Already Studied" flow gives 2 pts, no reflection
import StudyJournalModal from './StudyJournalModal';
import { type JourneyResult } from './AcademicJourneyGame';
const AcademicJourneyGame = lazy(() => import('./AcademicJourneyGame'));
import ToolErrorBoundary from './ToolErrorBoundary';
import PointsPanel from './PointsPanel';
import { useNavigation } from '../contexts/NavigationContext';
import { ToolArtwork, ToolIntroductionContext } from './launchpad/ToolMasthead';
import LaunchpadToolCard from './launchpad/LaunchpadToolCard';
import PhoneLaunchpad, { LaunchpadToolSearch } from './launchpad/PhoneLaunchpad';
import { TopBar } from './ui/Bars';
import './launchpad/workshop-7.css';
import { Glyph, IconButton, TextButton } from './ui/Button';
import { Menu } from './ui/Menu';
import { SearchField } from './ui/Field';
import ThemeArtwork from './ThemeArtwork';
import './launchpad/catalogue.css';
import { ToolBarContext, type ToolBarState } from './launchpad/toolBar';
import { OpenInPlaceContext } from './launchpad/openInPlace';
import { holdLinkInPlace } from '../utils/inPlaceLink';
import { isLeavingTool } from './launchpad/leavingTools';
import { type ToolIconKey } from './ToolIconBlob';
import { isActiveSeniorYear, isLcaYear } from '../utils/authUtils';
import LaunchpadGuidance from './LaunchpadGuidance';
import { trackFunnel } from '../utils/funnel';
import { staffMessageText } from '../data/staffEncouragement';
import { type ToolRecommendation } from './launchpadGuidanceData';
import { useOptionalProgress } from '../contexts/ProgressContext';
import { DEMO_STUDENT_UID } from '../data/devStudent';
import { type ProgressDocument } from '../services/progressRepository';
import { matchesToolSearch, PRACTICE_TOOL_IDS } from './launchpadSearch';
import { useMobileAppDesign } from '../hooks/useMobileAppDesign';
import { usePhone } from '../hooks/useNativePhone';
import { trackProgrammeEvent, trackProgrammeExposures } from '../utils/programmeAnalytics';

// ── Editorial chrome registry ──────────────────────────────────────────
//
// All chrome (theme colour, eyebrow, subtitle, icon, whether to show the
// auto ToolHeader) lives in one place so the launchpad grid and the
// active-tool header use identical metadata.
//
// `showHeader: false` is reserved for genuinely task-dense workspaces where
// repeated chrome costs useful working space. Narrative and strategic tools
// keep the shared header so they remain recognisably part of Launchpad.

interface ToolChrome {
  themeColor: string;
  eyebrow: string;
  subtitle: string;
  showHeader: boolean;
}

/**
 * Tools that lay out their own work surface rather than living in the shared
 * reading column. `max-w-4xl` yields 848px of usable width, which is right for a
 * page of prose and wrong for a two-pane workspace.
 */
const WIDE_TOOLS = new Set(['mark-bank', 'listening-studio', 'your-possible-life', 'war-room', 'journey', 'planner', 'paper-trail', 'coursework-companion']);

/** Opening a tool or going Back: the old surface leaves at once and the new one fades in
 *  over 150ms on --ease-out (references/motion.md: entering 150 to 300ms, opacity only). */
const TOOL_SWAP_ENTER = { duration: 0.15, ease: [0.23, 1, 0.32, 1] } as const;
const TOOL_SWAP_EXIT = { opacity: 0, transition: { duration: 0 } } as const;

const TOOL_CHROME: Record<string, ToolChrome> = {
  'journey':         { themeColor: '#8B82B8', eyebrow: 'Track · Simulator',           subtitle: 'Navigate the choices of your final school year, then turn the outcome into a practical next step.', showHeader: true },
  // Compatibility alias for old links. It now opens Points Passport directly
  // on Grade Planner, so students see one points product rather than two.
  'cao-simulator':   { themeColor: '#B8A079', eyebrow: 'Track · Points planning',      subtitle: 'Your points, mock history, grade plans and course reach in one place.',             showHeader: false  },
  'planner':         { themeColor: '#7DA37A', eyebrow: 'Plan · Planner',              subtitle: 'A data-driven study planner powered by your subject goals.',                       showHeader: false  },
  'war-room':        { themeColor: COLORS.accent, eyebrow: 'Make your next move', subtitle: 'A clear focus, with the evidence behind it.', showHeader: true },
  // Comeback Engine owns its editorial page heading; the shared ToolHeader
  // repeated both the product name and the only h1 on the page.
  'comeback':        { themeColor: '#E08938', eyebrow: 'Plan · Comeback',             subtitle: 'Find your quickest wins and build a comeback plan.',                                showHeader: false },
  'future-finder':   { themeColor: '#C76489', eyebrow: 'Understand · Career discovery', subtitle: 'Discover the courses, careers, and possible lives that fit who you are.',         showHeader: false  },
  // The intro, quiz progress and results each provide their own stage heading.
  // Keeping the shared hero mounted above all three pushed the first action
  // beneath the fold on compact iPhones.
  'future-finder-revamped': { themeColor: '#C76489', eyebrow: 'Understand · Interests (RIASEC)', subtitle: 'Discover the courses, careers and lives that fit who you are — your interests matched to CAO courses, points kept honest.', showHeader: false },
  // Compatibility alias: old Syllabus X-Ray links now open War Room directly
  // on its cohort-safe Subject Coverage view.
  'syllabus-xray':   { themeColor: COLORS.accent, eyebrow: 'Plan · Subject coverage',     subtitle: 'Your official topic map, confidence and debrief gaps in one trusted workspace.', showHeader: true  },
  'points-passport': { themeColor: '#B8A079', eyebrow: 'Track · Tracker',             subtitle: 'Mock trends and grade bargains, all at a glance.',                                  showHeader: false  },
  'exam-reps':       { themeColor: '#5E9C7B', eyebrow: 'Technique · Practice',        subtitle: 'One real exam question at a time — marked the examiner’s way, so you see exactly where the marks were.', showHeader: true  },
  'college-compass': { themeColor: '#2A7D6F', eyebrow: 'Plan · Roadmap',              subtitle: 'Your year-by-year runway to college — every CAO, HEAR, DARE and scholarship deadline, in order.', showHeader: false },
  'catch-up-lane':   { themeColor: '#0E9AA8', eyebrow: 'Catch up · Recovery',         subtitle: 'Missed some classes? Pick a subject and get caught up one quick topic at a time — no catch-up is too small.', showHeader: false  },
  // No header. Mark Bank is used daily, and a tool built for daily use must not
  // re-explain itself daily: the eyebrow, title and subtitle cost ~238px at the top
  // of every screen INCLUDING every review card, which is where the exam question
  // should be. The subtitle still does its job on the tool tile, read once.
  'mark-bank':       { themeColor: '#123B2B', eyebrow: 'Practice · Flashcards', subtitle: 'Flashcards made from real exam questions, marked point by point against the real scheme and brought back to you right before you\u2019d forget them.', showHeader: false },
  // No header, for Mark Bank's reason: it is this same tool on its listening front page.
  'listening-studio': { themeColor: '#1A1A1A', eyebrow: 'Practice · Listening', subtitle: 'Sit a listening with the recording beside the questions, then mark each part against the real scheme.', showHeader: false },
  'paper-trail':     { themeColor: '#33658A', eyebrow: 'Understand · Exam archive',   subtitle: 'Every past paper and marking scheme, free — your subjects, your level, three taps.', showHeader: false },
  'topic-atlas':     { themeColor: '#B4530A', eyebrow: 'Understand · Topic map',      subtitle: 'Every question the SEC has ever asked, mapped by topic — with the marking scheme one tap away.', showHeader: false },
  'diagram-vault':   { themeColor: COLORS.accent, eyebrow: 'Understand · Exam diagrams',  subtitle: 'Every diagram, graph, map and chart that has come up — cropped from the paper and decoded.', showHeader: true },
  'answer-architect': { themeColor: COLORS.accent, eyebrow: 'Understand · Top-answer skeletons', subtitle: 'The mark-earning skeleton of a top answer — the beats a full-marks answer hits, in order, from the SEC scheme.', showHeader: true },
  'definition-drill': { themeColor: COLORS.accent, eyebrow: 'Understand · Key definitions', subtitle: 'Drill the exact mark-earning wording the SEC scheme awards the definition marks for.', showHeader: true },
  'coursework-companion': { themeColor: COLORS.accent, eyebrow: 'Coursework Studio', subtitle: 'Keep the evidence. Make the connection. Know your next move.', showHeader: false },
  'command-word-reflex': { themeColor: '#6366F1', eyebrow: 'Technique · Exam skills', subtitle: 'Half of exam technique is reading the question right. Spot the command word in real questions and learn what it’s really asking — and the trap that loses marks.', showHeader: false },
  'how-they-did-it':  { themeColor: '#0E7C6B', eyebrow: 'Real people. Useful moves.', subtitle: 'See the route they took, and a move you can borrow.', showHeader: true },
  // The experience has its own stage header and editorial title on every step.
  // A second full ToolHeader duplicated both identity and heading hierarchy.
  'your-possible-life': { themeColor: '#2E6E8E', eyebrow: 'Understand · Career discovery', subtitle: 'Explore real careers, step inside an ordinary day, and keep routes that feel worth testing.', showHeader: false },
  'oral-trainer':    { themeColor: '#4C8C5E', eyebrow: 'Technique · Speaking exam', subtitle: 'The one exam no app prepares you for — the oral. Rehearse it out loud, record yourself, and know exactly where you stand on every part.', showHeader: true },
  'examiners-chair': { themeColor: '#9E4A3E', eyebrow: 'Technique · Marking literacy', subtitle: 'Sit on the other side of the desk. Mark real-style scripts against the real SEC rules, and learn to see your own answers the way the examiner will.', showHeader: true },
};

const MOBILE_TOOL_TITLES: Record<string, string> = { 'mark-bank': 'Mark Bank' };
/** The small line over each tool's name in the bar (board c-launch-header, "One header for every
 *  Launchpad tool"); a tool not listed keeps its family line from TOOL_CHROME. */
const MOBILE_TOOL_EYEBROWS: Record<string, string> = {
      'mark-bank': 'The practice library', planner: 'A little structure',
      'points-passport': 'Your grades, made visible', 'future-finder-revamped': 'Start with you',
      'paper-trail': 'Your exam archive', 'topic-atlas': 'Follow the topic',
      'coursework-companion': 'Keep the evidence', 'listening-studio': 'Sit a real listening',
      comeback: 'A fresh starting point', 'college-compass': 'Your runway to college',
      'command-word-reflex': 'Read the question right',
    };
/** The tools whose laptop column is the boards' 904px, bar and page alike (area 7a; the list too; area 7b's tools). */
const LP7_COLUMN_TOOLS = new Set(['planner', 'future-finder-revamped', 'points-passport', 'college-compass', 'coursework-companion', 'comeback', 'command-word-reflex', 'how-they-did-it']);
/**
 * On a laptop these take the frame's laptop page (`.frame-laptop-page`, tokens.md "The laptop page"; Alex,
 * 29 Nov 2026, of every laptop screen spread out: "implement that"): the bar's column and the page share it,
 * the room beside the sidebar less 48px at each side, up to 1280px. 'catalogue' is the list of tools. A tool
 * joins when its own page has been spread out to match (area 12d, group by group); until then it keeps its
 * own column. Phones and iPads never take it.
 */
const LAPTOP_PAGE_TOOLS = new Set(['catalogue', 'paper-trail', 'mark-bank', 'planner', 'topic-atlas', 'points-passport', 'future-finder-revamped', 'college-compass', 'coursework-companion', 'command-word-reflex', 'comeback', 'how-they-did-it']);
/** The Launchpad's categories, in one menu (board c-launch-header: "All tools"). */
const CATEGORY_OPTIONS = [
  { value: 'all', label: 'All tools' },
  { value: 'understand', label: 'Understand' },
  { value: 'practice', label: 'Practice' },
  { value: 'plan', label: 'Plan' },
  { value: 'track', label: 'Track' },
] as const;
/** The Workshop's tools have no drawing of their own yet: their bar carries none, rather than a broken image (area 7b). */
const WORKSHOP_TOOLS_WITHOUT_ART = new Set(['diagram-vault', 'answer-architect', 'definition-drill', 'oral-trainer', 'examiners-chair']);
/** The Launchpad's own drawing in its bar on a phone: the card dealer (its board, 26 Nov 2026). */
const LAUNCHPAD_ART = '/assets/star-crew/companions/card-dealer.png';


interface StudyNowBlock {
  subject: string;
  sessionType: 'new-learning' | 'practice' | 'revision';
  durationMinutes: number;
  dateKey: string;
  blockId: string;
}

interface InnovationZoneProps {
  onBack: () => void;
  user?: { uid: string; school?: string; yearGroup?: YearGroup; curriculumLevel?: 'junior' | 'senior' } | null;
  /** Profile already loaded by ProgressContext. It unlocks tools immediately
   *  and is the fallback when the local-only dev session cannot read Firestore. */
  initialSubjectProfile?: StudentSubjectProfile | null;
  savedJourneyResult?: JourneyResult | null;
  onJourneyComplete?: (result: JourneyResult) => void;
  settings: UserSettings;
  updateSetting: <K extends keyof UserSettings>(key: K, value: UserSettings[K]) => void;
  onCosmeticUnlocksChange?: (unlocks: CosmeticUnlocks) => void;
  onStudyNow?: (block: StudyNowBlock) => void;
  dismissedGuides?: Record<string, string>;
  onDismissGuide?: (id: string) => void;
}

// ─── Data Validation Helpers ─────────────────────────────────────────────────

/** Ensures a value is a finite number, falling back to a default. */
function safeNum(val: unknown, fallback: number = 0): number {
    if (typeof val === 'number' && Number.isFinite(val)) return val;
    return fallback;
}

/** Validates PointsData from Firestore, ensuring no NaN or undefined values. */
function validatePointsData(raw: unknown): PointsData {
    if (!raw || typeof raw !== 'object') return { totalEarned: 0, totalSpent: 0 };
    const obj = raw as Record<string, unknown>;
    return {
        totalEarned: safeNum(obj.totalEarned),
        totalSpent: safeNum(obj.totalSpent),
    };
}

const EMPTY_PROGRESS_DOC: ProgressDocument = {};
const NOOP_DEMO_UPDATE: (updater: (current: ProgressDocument) => ProgressDocument) => void = () => {};

// ─── InnovationZone ──────────────────────────────────────────────────────────

const InnovationZone: React.FC<InnovationZoneProps> = ({ onBack: _onBack, user, initialSubjectProfile, savedJourneyResult, onJourneyComplete, settings: _settings, updateSetting: _updateSetting, onCosmeticUnlocksChange, onStudyNow, dismissedGuides: _dismissedGuides, onDismissGuide: _onDismissGuide }) => {
    const mobileAppDesign = useMobileAppDesign();
    // A phone's list of tools is its own screen (launchpad/PhoneLaunchpad.tsx); an iPad keeps the rows and boxes.
    const phone = usePhone();
    const [findingTool, setFindingTool] = useState(false);
    const { showToast } = useToast();
    const progress = useOptionalProgress();
    const rawProgressDoc = progress?.rawProgressDoc ?? EMPTY_PROGRESS_DOC;
    const updateDemoProgress = progress?.updateDemoProgress ?? NOOP_DEMO_UPDATE;
    const isDemo = user?.uid === DEMO_STUDENT_UID;
    const nav = useNavigation();
    // A tool shut to this student (toolClosedForCycle: Mark Bank, Topic Atlas or Listening Studio for a
    // junior student until a Junior Cycle subject is released) never shows, however it was reached (an old
    // address, a remembered tool, a link or a hand-off): the Launchpad's front page shows in its place and
    // takes over its history entry, so Back does not return to it.
    const requestedTool = nav.state.activeTool;
    const activeTool = toolClosedForCycle(requestedTool, user?.curriculumLevel) ? null : requestedTool;
    const setActiveTool = nav.setActiveTool;
    useEffect(() => {
        if (requestedTool && !activeTool) setActiveTool(null, { replace: true });
    }, [requestedTool, activeTool, setActiveTool]);
    const navigateToModule = nav.navigateToModule;
    const handleJourneySelectModule = useCallback((moduleId: string) => {
        // This is the one route that should expose “Back to Journey Results”.
        // Other module links—including the global profile's Today's Focus—are
        // deliberately source-neutral even if Journey is open underneath.
        navigateToModule(moduleId, 'innovation-zone', null, true);
    }, [navigateToModule]);

    // Retired tool aliases keep old bookmarks and persisted navigation useful.
    useEffect(() => {
        if (activeTool === 'career-paths') setActiveTool('your-possible-life');
    }, [activeTool, setActiveTool]);

    // Each Launchpad tool is a new screen even though it shares this route.
    // Reset the document scroll so a student never inherits the previous
    // tool's position and lands halfway through the next one.
    useEffect(() => {
        const scrollRoot = document.scrollingElement ?? document.documentElement;
        scrollRoot.scrollTop = 0;
        scrollRoot.scrollLeft = 0;
    }, [activeTool]);
    const [subjectProfile, setSubjectProfile] = useState<StudentSubjectProfile | null>(() => (
        initialSubjectProfile ? { restDays: [], ...initialSubjectProfile } : null
    ));
    const [showOnboarding, setShowOnboarding] = useState(false);
    const [profileLoaded, setProfileLoaded] = useState(Boolean(initialSubjectProfile));
    const [pendingToolId, setPendingToolId] = useState<string | null>(null);
    const [timetableCompletions, setTimetableCompletions] = useState<TimetableCompletions>({});
    const [timetableStreak, setTimetableStreak] = useState<TimetableStreak>({ currentStreak: 0, lastActiveDate: '', longestStreak: 0 });
    const [reflections, setReflections] = useState<StudyReflection[]>([]);
    const [, setPointsData] = useState<PointsData>({ totalEarned: 0, totalSpent: 0 });
    const [cosmeticUnlocks, setCosmeticUnlocks] = useState<CosmeticUnlocks>({ avatarSeeds: [], themeColors: [], cardStyles: [] });
    const [plannerSkippedBlocks, setPlannerSkippedBlocks] = useState<string[]>([]);
    const [earnedRest, setEarnedRest] = useState<EarnedRest>({ skippedSessions: [], restDayPasses: [] });
    const [schoolEvents, setSchoolEvents] = useState<SchoolEvent[]>([]);
    const [gcRecommendations, setGcRecommendations] = useState<Record<string, { fromName: string; message?: string }>>({});

    // Load school events for student's school + year group
    useEffect(() => {
        if (!user?.school) return;
        let cancelled = false;
        const loadEvents = async () => {
            try {
                const eventsDoc = await getDoc(doc(db, 'gcEvents', user.school!));
                if (cancelled) return;
                if (eventsDoc.exists()) {
                    const data = eventsDoc.data();
                    const allEvents: SchoolEvent[] = data.events || [];
                    const yg = user.yearGroup || '6th';
                    setSchoolEvents(allEvents.filter(e => e.yearGroup === 'both' || e.yearGroup === yg));
                }
            } catch (err) {
                if (!cancelled) console.error('Failed to load school events:', err);
            }
        };
        loadEvents();
        return () => { cancelled = true; };
    }, [user?.school, user?.yearGroup]);

    // Refs to always access latest state in callbacks (avoids stale closures)
    const cosmeticUnlocksRef = useRef(cosmeticUnlocks);
    cosmeticUnlocksRef.current = cosmeticUnlocks;
    const onCosmeticUnlocksChangeRef = useRef(onCosmeticUnlocksChange);
    onCosmeticUnlocksChangeRef.current = onCosmeticUnlocksChange;
    const [showJournal, setShowJournal] = useState(false);
    // Points panel is hidden by default; revealed by the `?` tooltip
    // button in the header. Pure local state — the old persisted-guide
    // flow was retired since the panel no longer interrupts on landing.
    const [showPointsPanel, setShowPointsPanel] = useState(false);
    const hidePointsPanel = useCallback(() => setShowPointsPanel(false), []);
    const togglePointsPanel = useCallback(() => setShowPointsPanel(v => !v), []);

    // ProgressContext is the immediate source of truth. This also makes the
    // local dev account fully usable: its reserved uid has no Firebase token,
    // so the refresh below is expected to be rejected by security rules.
    useEffect(() => {
        if (!initialSubjectProfile) return;
        setSubjectProfile({ restDays: [], ...initialSubjectProfile });
        setProfileLoaded(true);
    }, [initialSubjectProfile]);

    // Refresh the subject profile and supporting Launchpad data from Firebase.
    useEffect(() => {
        if (!user?.uid) {
            setProfileLoaded(true);
            return;
        }
        if (isDemo) {
            const data = rawProgressDoc;
            if (data.subjectProfile) setSubjectProfile({ restDays: [], ...data.subjectProfile });
            setTimetableCompletions(data.timetableCompletions ?? {});
            setPlannerSkippedBlocks(Array.isArray(data.plannerSkippedBlocks) ? data.plannerSkippedBlocks.filter((id): id is string => typeof id === 'string') : []);
            if (data.timetableStreak) setTimetableStreak(data.timetableStreak);
            setReflections(data.reflections ?? []);
            setPointsData(validatePointsData(data.pointsData));
            setCosmeticUnlocks({
                avatarSeeds: [], themeColors: [], cardStyles: [],
                ...(data.cosmeticUnlocks ?? {}),
            });
            setEarnedRest({ skippedSessions: [], restDayPasses: [], ...(data.earnedRest ?? {}) } as EarnedRest);
            setProfileLoaded(true);
            return;
        }
        let cancelled = false;
        const loadProfile = async () => {
            try {
                const progressDoc = await getDoc(doc(db, 'progress', user.uid));
                if (cancelled) return;
                if (progressDoc.exists()) {
                    const data = progressDoc.data();
                    setPlannerSkippedBlocks(Array.isArray(data.plannerSkippedBlocks) ? data.plannerSkippedBlocks.filter((id: unknown): id is string => typeof id === 'string') : []);
                    if (data.subjectProfile) {
                        setSubjectProfile({ restDays: [], ...data.subjectProfile } as StudentSubjectProfile);
                    }
                    if (data.timetableCompletions) {
                        setTimetableCompletions(data.timetableCompletions as TimetableCompletions);
                    }
                    if (data.timetableStreak) {
                        setTimetableStreak(data.timetableStreak as TimetableStreak);
                    }
                    if (data.reflections) {
                        setReflections(data.reflections as StudyReflection[]);
                    }
                    setPointsData(validatePointsData(data.pointsData));
                    if (data.cosmeticUnlocks) {
                        setCosmeticUnlocks({
                            avatarSeeds: [],
                            themeColors: [],
                            cardStyles: [],
                            ...data.cosmeticUnlocks,
                        });
                    }
                    if (data.earnedRest) {
                        setEarnedRest(data.earnedRest as EarnedRest);
                    }
                }
            } catch (err) {
                if (!cancelled) console.error('Failed to load subject profile:', err);
            }
            if (!cancelled) setProfileLoaded(true);
        };
        loadProfile();
        return () => { cancelled = true; };
    }, [user?.uid, isDemo, rawProgressDoc]);

    // Load GC recommendations from notifications
    useEffect(() => {
        if (!user?.uid || isDemo) return;
        let cancelled = false;
        const loadRecommendations = async () => {
            try {
                const notifications = await getNotifications(user.uid);
                const recMap: Record<string, { fromName: string; message?: string }> = {};
                for (const n of notifications) {
                    if (n.type === 'gc-recommendation' && !n.read && n.actionToolId && !recMap[n.actionToolId]) {
                        // Preset text only — never the stored body. See data/staffEncouragement.
                        // fromGCName is stamped server-side now; the slice bounds legacy documents
                        // written before staff notification writes were server-mediated.
                        recMap[n.actionToolId] = { fromName: (n.fromGCName || 'your counsellor').slice(0, 50), message: staffMessageText(n.messageId, '') };
                    }
                }
                if (!cancelled) setGcRecommendations(recMap);
            } catch (err) { console.error('Failed to load GC recommendations:', err); }
        };
        loadRecommendations();
        return () => { cancelled = true; };
    }, [user?.uid, isDemo]);

    const handleOnboardingComplete = useCallback(async (profile: StudentSubjectProfile) => {
        setShowOnboarding(false);
        if (pendingToolId) {
            setActiveTool(pendingToolId);
            setPendingToolId(null);
        }
        // Commit OPTIMISTICALLY, then roll back if the write is actually
        // rejected.
        //
        // Do NOT gate this on the awaited setDoc: firebase.ts enables
        // persistentLocalCache, and with offline persistence a setDoc promise
        // settles only on SERVER acknowledgement. Offline it never resolves
        // AND never rejects — so awaiting first would leave a student on flaky
        // school wifi staring at an empty tool body with every profile-gated
        // tool locked until they fully reloaded the app, with no error and no
        // spinner. The write itself is safe: Firestore applies it to the local
        // cache immediately and flushes it when the connection returns.
        const previousProfile = subjectProfile;
        setSubjectProfile(profile);
        if (user?.uid) {
            if (isDemo) {
                updateDemoProgress(current => ({ ...current, subjectProfile: profile }));
            } else setDoc(doc(db, 'progress', user.uid), { subjectProfile: profile }, { merge: true })
                .catch(err => {
                    console.error('Failed to save subject profile:', err);
                    showToast('Couldn\'t save your subjects — please try again', 'error');
                    setSubjectProfile(previousProfile);
                });
        }
    }, [user?.uid, pendingToolId, setActiveTool, subjectProfile, isDemo, updateDemoProgress]);

    const _getStreakMultiplier = useCallback((streak: number): number => {
        if (streak >= 14) return 2.5;
        if (streak >= 7) return 2.0;
        if (streak >= 3) return 1.5;
        return 1.0;
    }, []);

    const executeToggle = useCallback((dateKey: string, blockId: string, completed: boolean, extraFirestoreData?: Record<string, any>, demoPointsEarned = 0) => {
        setTimetableCompletions(prev => {
            const updated = { ...prev };
            const dayArr = [...(updated[dateKey] ?? [])];
            const wasCompleted = dayArr.includes(blockId);
            if (completed) {
                if (!wasCompleted) {
                    dayArr.push(blockId);
                }
            } else {
                const idx = dayArr.indexOf(blockId);
                if (idx >= 0) dayArr.splice(idx, 1);
            }
            const dayEmptied = dayArr.length === 0;
            if (dayEmptied) {
                delete updated[dateKey];
            } else {
                updated[dateKey] = dayArr;
            }

            const restDays = subjectProfile?.restDays ?? [];
            const { currentStreak, lastActiveDate } = computeStreak(updated, restDays, new Date(), earnedRest.restDayPasses);
            const newLongest = Math.max(timetableStreak.longestStreak, currentStreak);
            const newStreak: TimetableStreak = { currentStreak, lastActiveDate, longestStreak: newLongest };
            setTimetableStreak(newStreak);

            if (user?.uid) {
                if (isDemo) {
                    updateDemoProgress(current => ({
                        ...current,
                        timetableCompletions: updated,
                        timetableStreak: newStreak,
                        pointsData: demoPointsEarned > 0
                            ? { ...current.pointsData, totalEarned: (current.pointsData?.totalEarned ?? 0) + demoPointsEarned }
                            : current.pointsData,
                    }));
                    return updated;
                }
                // `delete updated[dateKey]` only removes the day locally — a
                // merge:true setDoc builds its field mask from the keys that ARE
                // present, so an omitted key is left untouched on the server.
                // Un-ticking the last block of a day therefore looked like it
                // worked and silently came back on reload, leaving the GC's
                // "active days" permanently ahead of the student's own count.
                // deleteField() is legal inside a merge setDoc; a dotted path
                // string is not (that's updateDoc-only syntax).
                const completionsPayload: Record<string, any> = { ...updated };
                if (dayEmptied) completionsPayload[dateKey] = deleteField();

                setDoc(doc(db, 'progress', user.uid), {
                    timetableCompletions: completionsPayload,
                    timetableStreak: newStreak,
                    ...extraFirestoreData,
                }, { merge: true }).catch(err => { console.error('Failed to save completions:', err); showToast('Couldn\'t save — check your connection', 'error'); });
            }

            return updated;
        });
    }, [subjectProfile?.restDays, timetableStreak.longestStreak, user?.uid, earnedRest.restDayPasses, isDemo, updateDemoProgress]);

    const handleToggleCompletion = useCallback(async (dateKey: string, blockId: string, completed: boolean) => {
        // "Already studied" now logs the block's session (components/study/LogSessionSheet.tsx;
        // Alex, 4 Dec 2026): the log carries the Journey Points, at half the timer's rate, and
        // this only marks the block done, which keeps the planner streak as it was. The flat
        // 5 JP a tick is gone, so there is nothing to farm by ticking and un-ticking.
        // executeToggle is idempotent about the completion.
        if (completed && !(timetableCompletions[dateKey] ?? []).includes(blockId) && !isDemo) {
            trackProgrammeEvent('plan_activity_completed', { source: 'timetable' });
        }
        executeToggle(dateKey, blockId, completed);
    }, [executeToggle, isDemo, timetableCompletions]);

    const handleSkipPlannerBlock = (dateKey: string, blockId: string, skipped: boolean) => {
        const key = `${dateKey}|${blockId}`;
        const previous = plannerSkippedBlocks;
        const next = skipped ? [...new Set([...previous, key])] : previous.filter(id => id !== key);
        setPlannerSkippedBlocks(next);
        if (isDemo) updateDemoProgress(current => ({ ...current, plannerSkippedBlocks: next }));
        else if (user?.uid) saveInBackground(setDoc(doc(db, 'progress', user.uid), { plannerSkippedBlocks: next }, { merge: true }), 'InnovationZone.savePlannerSkips', () => setPlannerSkippedBlocks(previous));
    };

    const handleToolClick = useCallback((toolId: string, needsProfile: boolean) => {
        if (needsProfile && !profileLoaded) return;
        if (needsProfile && !subjectProfile) {
            setPendingToolId(toolId);
            setShowOnboarding(true);
            return;
        }
        // The end of the first-run funnel: the student is out of setup and
        // actually using the product. Deduped per session, so this records
        // "reached a tool", not tool popularity.
        if (!isDemo) trackFunnel('first_tool_opened');
        setActiveTool(toolId);
    }, [subjectProfile, profileLoaded, setActiveTool, isDemo]);

    const persistProfileUpdate = useCallback((updated: StudentSubjectProfile) => {
        const previous = subjectProfile;
        setSubjectProfile(updated);
        if (!user?.uid) return;
        if (isDemo) {
            updateDemoProgress(current => ({ ...current, subjectProfile: updated }));
            return;
        }
        saveInBackground(
            setDoc(doc(db, 'progress', user.uid), { subjectProfile: updated }, { merge: true }),
            'InnovationZone.saveSubjectProfile',
            () => setSubjectProfile(previous),
        );
    }, [subjectProfile, user?.uid, isDemo, updateDemoProgress]);

    // Curriculum level — used by the tools array below for curriculum-aware
    // titles (e.g. Future Finder → "Subject Explorer" for JC users) and by
    // the filter further down. Declared here so the tools array can read it.
    const curriculumLevel = user?.curriculumLevel ?? 'senior';
    // Mark Bank, Listening Studio and Topic Atlas read the student's cycle: a junior student is offered the
    // released Junior Cycle subjects only, and while none is released both tools are exactly as before.
    const markBankCycle = curriculumLevel === 'junior' ? 'junior' as const : 'senior' as const;
    const juniorAtlasSubjectIds = curriculumLevel === 'junior' && juniorToolOpen('topic-atlas') ? JUNIOR_RELEASED_SUBJECT_IDS : undefined;

    const tools = [
        {
            id: 'journey', title: 'Academic Journey Simulator', description: 'Navigate the choices of your final school year.', icon: GitBranch, needsProfile: false,
            curriculum: 'senior' as const,
            tag: 'Simulator', accentHex: '#f59e0b', gridClass: 'md:col-span-3',
            iconBg: 'bg-amber-100 dark:bg-amber-900/30', iconColor: 'text-amber-600 dark:text-amber-400',
            accentBarColor: 'bg-amber-500', tagBg: 'bg-amber-100 dark:bg-amber-900/30', tagText: 'text-amber-700 dark:text-amber-400',
            hoverBorder: 'hover:border-amber-400/50 dark:hover:border-amber-500/40',
            component: <AcademicJourneyGame onSelectModule={handleJourneySelectModule} user={user} savedJourneyResult={savedJourneyResult} onJourneyComplete={onJourneyComplete} />,
        },
        {
            id: 'cao-simulator', title: 'Points Passport', description: 'Your points, mock history and grade planner in one place.', icon: Calculator, needsProfile: true,
            curriculum: 'senior' as const,
            tag: 'Simulator', accentHex: '#64748b', gridClass: 'md:col-span-3',
            iconBg: 'bg-slate-100 dark:bg-slate-800/40', iconColor: 'text-slate-600 dark:text-slate-300',
            accentBarColor: 'bg-slate-500', tagBg: 'bg-slate-100 dark:bg-slate-800/40', tagText: 'text-slate-600 dark:text-slate-300',
            hoverBorder: 'hover:border-slate-400/50 dark:hover:border-slate-500/40',
            component: subjectProfile && user ? <PointsPassport uid={user.uid} profile={subjectProfile} onProfileChange={handleOnboardingComplete} initialTab="planner" onOpenSettings={() => setShowOnboarding(true)} /> : null,
        },
        {
            id: 'planner', title: 'Planner & Study', description: 'Your day, in manageable blocks.', icon: CalendarDays, needsProfile: true,
            curriculum: 'both' as const,
            tag: 'Planner', accentHex: '#6366f1', gridClass: 'md:col-span-2',
            iconBg: 'bg-indigo-100 dark:bg-indigo-900/30', iconColor: 'text-indigo-600 dark:text-indigo-400',
            accentBarColor: 'bg-indigo-500', tagBg: 'bg-indigo-100 dark:bg-indigo-900/30', tagText: 'text-indigo-700 dark:text-indigo-400',
            hoverBorder: 'hover:border-indigo-400/50 dark:hover:border-indigo-500/40',
            component: subjectProfile ? <SpacedRepetitionTimetable profile={subjectProfile} uid={user?.uid} onOpenSettings={() => setShowOnboarding(true)} completions={timetableCompletions} streak={timetableStreak} onToggleCompletion={handleToggleCompletion} onOpenJournal={() => setShowJournal(true)} skippedSessions={earnedRest.skippedSessions} deferredBlocks={plannerSkippedBlocks} onSkipBlock={handleSkipPlannerBlock} onPlanSettingsChange={(restDays, defaultBlockDuration) => persistProfileUpdate({ ...subjectProfile, restDays, defaultBlockDuration })} onStudyNow={onStudyNow} schoolEvents={schoolEvents} onBlockDurationChange={(_s, _t, newDuration) => persistProfileUpdate({ ...subjectProfile, defaultBlockDuration: newDuration })} onRestDaysChange={(days) => persistProfileUpdate({ ...subjectProfile, restDays: days })} /> : null,
        },
        {
            id: 'war-room', title: 'War Room', description: 'Decide what needs your attention.', icon: Target, needsProfile: true,
            curriculum: 'senior' as const,
            tag: 'Strategy', accentHex: '#dc2626', gridClass: 'md:col-span-2',
            iconBg: 'bg-red-100 dark:bg-red-900/30', iconColor: 'text-red-600 dark:text-red-400',
            accentBarColor: 'bg-red-500', tagBg: 'bg-red-100 dark:bg-red-900/30', tagText: 'text-red-700 dark:text-red-400',
            hoverBorder: 'hover:border-red-400/50 dark:hover:border-red-500/40',
            component: subjectProfile ? <WarRoom onStudyTopic={selection => { queueTopicStudy(user!.uid, selection); nav.navigateToStudySession(); }} onPracticeTopic={(subjectId, topicId, level) => { queueTopicPractice(user!.uid, subjectId, topicId, level); setActiveTool('topic-atlas'); }} uid={user!.uid} profile={subjectProfile} timetableCompletions={timetableCompletions} skippedSessions={earnedRest.skippedSessions} onStudyNow={onStudyNow} /> : null,
        },
        {
            id: 'comeback', title: 'Comeback Engine', description: 'A realistic seven-day recovery plan built from your actual study pattern.', icon: Sunrise, needsProfile: true,
            curriculum: 'both' as const,
            tag: 'Comeback', accentHex: '#f97316', gridClass: 'md:col-span-2',
            iconBg: 'bg-orange-100 dark:bg-orange-900/30', iconColor: 'text-orange-600 dark:text-accent-text',
            accentBarColor: 'bg-accent', tagBg: 'bg-orange-100 dark:bg-orange-900/30', tagText: 'text-orange-700 dark:text-accent-text',
            hoverBorder: 'hover:border-accent/50 dark:hover:border-accent/40',
            component: subjectProfile ? <ComebackEngine uid={user!.uid} profile={subjectProfile} timetableCompletions={timetableCompletions} onOpenTool={setActiveTool} /> : null,
        },
        {
            // Option B (per Phase 2 spec): same tile, but the title and
            // description swap for JC users. Inside FutureFinder.tsx the
            // entire post-quiz output diverges — JC runs the cluster
            // matcher and renders the Subject Explorer results view.
            id: 'future-finder',
            title: curriculumLevel === 'junior' ? 'Subject Explorer' : 'Future Finder Old',
            description: curriculumLevel === 'junior'
              ? 'Find out which subjects you\'d enjoy in senior cycle.'
              : 'Discover college courses that fit who you are.',
            icon: Compass, needsProfile: true,
            // TEMP (pre-demo): hidden from Senior Cycle so the old Future Finder
            // doesn't show alongside the revamped 'future-finder-revamped' tile.
            // Restricted to 'junior' keeps this tile alive as the JC Subject Explorer.
            // To fully restore for senior, change back to 'both'.
            curriculum: 'junior' as const,
            tag: 'Career Discovery', accentHex: '#6366f1', gridClass: 'md:col-span-2',
            iconBg: 'bg-indigo-100 dark:bg-indigo-900/30', iconColor: 'text-indigo-600 dark:text-indigo-400',
            accentBarColor: 'bg-indigo-500', tagBg: 'bg-indigo-100 dark:bg-indigo-900/30', tagText: 'text-indigo-700 dark:text-indigo-400',
            hoverBorder: 'hover:border-indigo-400/50 dark:hover:border-indigo-500/40',
            // No "Explore these as careers": Your Possible Life has left the app for now (its door, leavingTools.ts).
            component: subjectProfile ? <FutureFinder uid={user!.uid} profile={subjectProfile} /> : null,
        },
        {
            id: 'future-finder-revamped', title: 'Future Finder', description: 'Start with your interests. Explore possible routes.', icon: Compass, needsProfile: true,
            curriculum: 'senior' as const,
            tag: 'Career Discovery', accentHex: '#C76489', gridClass: 'md:col-span-2',
            iconBg: 'bg-pink-100 dark:bg-pink-900/30', iconColor: 'text-pink-700 dark:text-pink-300',
            accentBarColor: 'bg-pink-500', tagBg: 'bg-pink-100 dark:bg-pink-900/30', tagText: 'text-pink-700 dark:text-pink-400',
            hoverBorder: 'hover:border-pink-400/50 dark:hover:border-pink-500/40',
            // No "Explore career paths": Your Possible Life has left the app for now (its door, leavingTools.ts).
            component: subjectProfile ? <FutureFinderRevamped uid={user!.uid} profile={subjectProfile} /> : null,
        },
        {
            // Retained only so saved links and old module completions keep
            // working. The catalogue hides this alias; Subject Coverage now
            // has one canonical home inside War Room.
            id: 'syllabus-xray', title: 'War Room · Subject Coverage', description: 'Your cohort-safe syllabus and confidence map.', icon: Target, needsProfile: true,
            curriculum: 'senior' as const,
            tag: 'Strategy', accentHex: COLORS.accent, gridClass: 'md:col-span-2',
            iconBg: 'bg-orange-100 dark:bg-orange-900/30', iconColor: 'text-orange-600 dark:text-accent-text',
            accentBarColor: 'bg-accent', tagBg: 'bg-orange-100 dark:bg-orange-900/30', tagText: 'text-orange-700 dark:text-accent-text',
            hoverBorder: 'hover:border-accent/50 dark:hover:border-accent/40',
            component: subjectProfile ? <WarRoom onStudyTopic={selection => { queueTopicStudy(user!.uid, selection); nav.navigateToStudySession(); }} onPracticeTopic={(subjectId, topicId, level) => { queueTopicPractice(user!.uid, subjectId, topicId, level); setActiveTool('topic-atlas'); }} uid={user!.uid} profile={subjectProfile} timetableCompletions={timetableCompletions} skippedSessions={earnedRest.skippedSessions} onStudyNow={onStudyNow} initialMode="review" initialReviewPanel="subjects" /> : null,
        },
        {
            id: 'points-passport', title: 'Points Passport', description: 'Your grades, points and possible next moves.', icon: Map, needsProfile: true,
            curriculum: 'senior' as const,
            tag: 'Tracker', accentHex: '#0ea5e9', gridClass: 'md:col-span-2',
            iconBg: 'bg-sky-100 dark:bg-sky-900/30', iconColor: 'text-sky-600 dark:text-sky-400',
            accentBarColor: 'bg-sky-500', tagBg: 'bg-sky-100 dark:bg-sky-900/30', tagText: 'text-sky-700 dark:text-sky-400',
            hoverBorder: 'hover:border-sky-400/50 dark:hover:border-sky-500/40',
            component: subjectProfile && user ? <PointsPassport uid={user.uid} profile={subjectProfile} onProfileChange={handleOnboardingComplete} onOpenSettings={() => setShowOnboarding(true)} /> : null,
        },
        {
            // Senior-cycle only (TY/5th/6th). `seniorYearsOnly` additionally
            // hides it from graduated users, who still map to the 'senior'
            // curriculum level (see isActiveSeniorYear). needsProfile:false —
            // it reads only the student's year, never their subject profile.
            id: 'college-compass', title: 'College Compass', description: 'Your runway to college: CAO, HEAR, DARE and scholarships, in order.', icon: Milestone, needsProfile: false,
            curriculum: 'senior' as const, seniorYearsOnly: true,
            tag: 'Roadmap', accentHex: '#2A7D6F', gridClass: 'md:col-span-3',
            iconBg: 'bg-teal-100 dark:bg-teal-900/30', iconColor: 'text-teal-700 dark:text-teal-300',
            accentBarColor: 'bg-teal-600', tagBg: 'bg-teal-100 dark:bg-teal-900/30', tagText: 'text-teal-700 dark:text-teal-400',
            hoverBorder: 'hover:border-teal-400/50 dark:hover:border-teal-500/40',
            component: <CollegeCompass uid={user?.uid} yearGroup={user?.yearGroup} examStartDate={subjectProfile?.examStartDate} />,
        },
        {
            id: 'catch-up-lane', title: 'Catch-Up Lane', description: 'Missed class? Get caught up, one quick topic at a time.', icon: Waypoints, needsProfile: false,
            // The content library covers both Junior Cycle and Leaving Cert.
            curriculum: 'both' as const,
            tag: 'Catch up', accentHex: '#0E9AA8', gridClass: 'md:col-span-2',
            iconBg: 'bg-cyan-100 dark:bg-cyan-900/30', iconColor: 'text-cyan-700 dark:text-cyan-300',
            accentBarColor: 'bg-cyan-500', tagBg: 'bg-cyan-100 dark:bg-cyan-900/30', tagText: 'text-cyan-700 dark:text-cyan-400',
            hoverBorder: 'hover:border-cyan-400/50 dark:hover:border-cyan-500/40',
            component: <CatchUpLane uid={user?.uid} studentSubjects={subjectProfile?.subjects.map(s => s.subjectName)} studentCycle={curriculumLevel === 'junior' ? 'junior-cycle' : 'leaving-cert'} />,
        },
        {
            id: 'mark-bank', title: 'Mark Bank', description: 'Flashcards from real exam questions, marked point by point, brought back before you forget.', icon: ListChecks, needsProfile: false,
            // Junior students too once a Junior Cycle subject is released (MarkBank/juniorRelease.ts); they are
            // then offered those subjects only.
            curriculum: juniorToolOpen('mark-bank') ? 'both' as const : 'senior' as const,
            tag: 'Spaced repetition', accentHex: '#123B2B', gridClass: 'md:col-span-2',
            iconBg: 'bg-emerald-100 dark:bg-emerald-900/30', iconColor: 'text-emerald-900 dark:text-emerald-300',
            accentBarColor: 'bg-emerald-800', tagBg: 'bg-emerald-100 dark:bg-emerald-900/30', tagText: 'text-emerald-900 dark:text-emerald-400',
            hoverBorder: 'hover:border-emerald-400/50 dark:hover:border-emerald-500/40',
            component: <MarkBank cycle={isLcaYear(user?.yearGroup) ? 'lca' : markBankCycle} examDate={subjectProfile?.examStartDate} uid={user?.uid} studentSubjects={subjectProfile?.subjects} onOpenListeningStudio={() => setActiveTool('listening-studio')} />,
        },
        {
            // Mark Bank's cards that carry a recording, sat as listenings (components/ListeningStudio).
            id: 'listening-studio', title: 'Listening Studio', description: 'Sit a listening with the recording beside the questions, then mark each part against the real scheme.', icon: Headphones, needsProfile: false,
            curriculum: juniorToolOpen('listening-studio') ? 'both' as const : 'senior' as const,
            tag: 'Listening', accentHex: '#1A1A1A', gridClass: 'md:col-span-2',
            iconBg: 'bg-zinc-100 dark:bg-surface-soft', iconColor: 'text-zinc-900 dark:text-zinc-200',
            accentBarColor: 'bg-zinc-800', tagBg: 'bg-zinc-100 dark:bg-surface-soft', tagText: 'text-zinc-900 dark:text-zinc-300',
            hoverBorder: 'hover:border-zinc-400/50 dark:hover:border-zinc-500/40',
            component: <MarkBank studio cycle={markBankCycle} examDate={subjectProfile?.examStartDate} uid={user?.uid} studentSubjects={subjectProfile?.subjects} onLeaveStudio={() => nav.navigateToInnovationZone()} />,
        },
        {
            id: 'paper-trail', title: 'Paper Trail', description: 'Every SEC past paper and marking scheme, three taps away.', icon: FileSearch, needsProfile: false,
            // 'both': serves Junior Cycle (new-spec) AND Leaving Cert / LCA papers (cycle-filtered picker).
            curriculum: 'both' as const,
            tag: 'Exam archive', accentHex: '#33658A', gridClass: 'md:col-span-2',
            iconBg: 'bg-sky-100 dark:bg-sky-900/30', iconColor: 'text-sky-800 dark:text-sky-300',
            accentBarColor: 'bg-sky-700', tagBg: 'bg-sky-100 dark:bg-sky-900/30', tagText: 'text-sky-800 dark:text-sky-400',
            hoverBorder: 'hover:border-sky-400/50 dark:hover:border-sky-500/40',
            component: <PaperTrail uid={user?.uid} studentSubjects={subjectProfile?.subjects.map(s => s.subjectName)} studentLevels={subjectProfile?.subjects.map(s => ({ name: s.subjectName, level: s.level }))} studentCycle={curriculumLevel === 'junior' ? 'junior-cycle' : 'leaving-cert'} isLca={isLcaYear(user?.yearGroup)} onboardingExamDate={subjectProfile?.examStartDate} onOpenTool={setActiveTool} />,
        },
        {
            id: 'topic-atlas', title: 'Topic Atlas', description: 'Every question ever asked, mapped by topic. Drill any topic across every year.', icon: Compass, needsProfile: false,
            curriculum: juniorToolOpen('topic-atlas') ? 'both' as const : 'senior' as const,
            tag: 'Topic map', accentHex: '#B4530A', gridClass: 'md:col-span-2',
            iconBg: 'bg-orange-100 dark:bg-orange-900/30', iconColor: 'text-orange-800 dark:text-orange-300',
            accentBarColor: 'bg-orange-700', tagBg: 'bg-orange-100 dark:bg-orange-900/30', tagText: 'text-orange-800 dark:text-accent-text',
            hoverBorder: 'hover:border-accent/50 dark:hover:border-accent/40',
            component: <PaperTrail uid={user?.uid} studentSubjects={subjectProfile?.subjects.map(s => s.subjectName)} studentLevels={subjectProfile?.subjects.map(s => ({ name: s.subjectName, level: s.level }))} studentCycle={curriculumLevel === 'junior' ? 'junior-cycle' : 'leaving-cert'} isLca={isLcaYear(user?.yearGroup)} onboardingExamDate={subjectProfile?.examStartDate} onOpenTool={setActiveTool} initialView="revise" atlasSubjectIds={juniorAtlasSubjectIds} />,
        },
        {
            id: 'diagram-vault', title: 'Diagram Vault', description: 'Every diagram, graph, map and chart that has come up in the exams — decoded.', icon: Images, needsProfile: false,
            // 'both': the figure corpus spans Junior Cycle and Leaving Cert subjects.
            curriculum: 'both' as const,
            tag: 'Exam diagrams', accentHex: COLORS.accent, gridClass: 'md:col-span-2',
            iconBg: 'bg-orange-100 dark:bg-orange-900/30', iconColor: 'text-orange-700 dark:text-orange-300',
            accentBarColor: 'bg-accent', tagBg: 'bg-orange-100 dark:bg-orange-900/30', tagText: 'text-orange-700 dark:text-accent-text',
            hoverBorder: 'hover:border-accent/50 dark:hover:border-accent/40',
            component: <DiagramVault studentSubjects={subjectProfile?.subjects.map(s => s.subjectName)} />,
        },
        {
            id: 'answer-architect', title: 'Answer Architect', description: 'The mark-earning skeleton of a top answer — the beats a full-marks answer is built from, in order.', icon: ListChecks, needsProfile: false,
            curriculum: 'senior' as const,
            tag: 'Top-answer skeletons', accentHex: COLORS.accent, gridClass: 'md:col-span-2',
            iconBg: 'bg-orange-100 dark:bg-orange-900/30', iconColor: 'text-orange-700 dark:text-orange-300',
            accentBarColor: 'bg-accent', tagBg: 'bg-orange-100 dark:bg-orange-900/30', tagText: 'text-orange-700 dark:text-accent-text',
            hoverBorder: 'hover:border-accent/50 dark:hover:border-accent/40',
            component: <AnswerArchitect studentSubjects={subjectProfile?.subjects.map(s => s.subjectName)} />,
        },
        {
            id: 'definition-drill', title: 'Definition Drill', description: 'Drill the exact mark-earning wording the SEC scheme awards the definition marks for.', icon: SpellCheck, needsProfile: false,
            curriculum: 'senior' as const,
            tag: 'Key definitions', accentHex: COLORS.accent, gridClass: 'md:col-span-2',
            iconBg: 'bg-orange-100 dark:bg-orange-900/30', iconColor: 'text-orange-700 dark:text-orange-300',
            accentBarColor: 'bg-accent', tagBg: 'bg-orange-100 dark:bg-orange-900/30', tagText: 'text-orange-700 dark:text-accent-text',
            hoverBorder: 'hover:border-accent/50 dark:hover:border-accent/40',
            component: <DefinitionDrill studentSubjects={subjectProfile?.subjects.map(s => s.subjectName)} />,
        },
        {
            id: 'coursework-companion', title: 'Coursework Studio', description: 'Keep your evidence, connect your thinking and move your project forward.', icon: FolderCheck, needsProfile: false,
            curriculum: 'senior' as const,
            tag: 'Coursework & projects', accentHex: COLORS.accent, gridClass: 'md:col-span-2',
            iconBg: 'bg-orange-100 dark:bg-orange-900/30', iconColor: 'text-orange-700 dark:text-orange-300',
            accentBarColor: 'bg-accent', tagBg: 'bg-orange-100 dark:bg-orange-900/30', tagText: 'text-orange-700 dark:text-accent-text',
            hoverBorder: 'hover:border-accent/50 dark:hover:border-accent/40',
            component: <CourseworkStudio uid={user?.uid} studentSubjects={subjectProfile?.subjects} examDate={subjectProfile?.examStartDate} yearGroup={user?.yearGroup} isLca={isLcaYear(user?.yearGroup)} />,
        },
        {
            id: 'oral-trainer', title: 'Irish Oral Trainer', description: 'Rehearse the Irish oral out loud, record yourself, and track your readiness on every part.', icon: Mic, needsProfile: false,
            curriculum: 'senior' as const,
            tag: 'Speaking exam', accentHex: '#4C8C5E', gridClass: 'md:col-span-2',
            iconBg: 'bg-emerald-100 dark:bg-emerald-900/30', iconColor: 'text-emerald-700 dark:text-emerald-300',
            accentBarColor: 'bg-emerald-500', tagBg: 'bg-emerald-100 dark:bg-emerald-900/30', tagText: 'text-emerald-700 dark:text-emerald-400',
            hoverBorder: 'hover:border-emerald-400/50 dark:hover:border-emerald-500/40',
            component: <OralExamTrainer uid={user?.uid} />,
        },
        {
            id: 'examiners-chair', title: 'The Examiner’s Chair', description: 'Mark scripts against the real SEC rules — and learn exactly where marks are won and lost.', icon: Stamp, needsProfile: false,
            curriculum: 'senior' as const,
            tag: 'Marking literacy', accentHex: '#9E4A3E', gridClass: 'md:col-span-2',
            iconBg: 'bg-rose-100 dark:bg-rose-900/30', iconColor: 'text-rose-800 dark:text-rose-300',
            accentBarColor: 'bg-rose-700', tagBg: 'bg-rose-100 dark:bg-rose-900/30', tagText: 'text-rose-800 dark:text-rose-400',
            hoverBorder: 'hover:border-rose-400/50 dark:hover:border-rose-500/40',
            component: <ExaminersChair uid={user?.uid} />,
        },
        {
            id: 'command-word-reflex', title: 'Command-Word Reflex', description: 'Spot the command word in real questions, and dodge the trap.', icon: Highlighter, needsProfile: false,
            // 'both': has Junior Cycle AND Leaving Cert content (cycle-grouped picker), so visible to JC and senior users.
            curriculum: 'both' as const,
            tag: 'Exam skills', accentHex: '#6366F1', gridClass: 'md:col-span-2',
            iconBg: 'bg-indigo-100 dark:bg-indigo-900/30', iconColor: 'text-indigo-700 dark:text-indigo-300',
            accentBarColor: 'bg-indigo-500', tagBg: 'bg-indigo-100 dark:bg-indigo-900/30', tagText: 'text-indigo-700 dark:text-indigo-400',
            hoverBorder: 'hover:border-indigo-400/50 dark:hover:border-indigo-500/40',
            component: <CommandWordReflex uid={user?.uid} studentSubjects={subjectProfile?.subjects.map(s => s.subjectName)} studentCycle={curriculumLevel === 'junior' ? 'junior-cycle' : 'leaving-cert'} />,
        },
        {
            id: 'how-they-did-it', title: 'How They Did It', description: 'Real people who started where you are, and the moves they made.', icon: Users, needsProfile: false,
            curriculum: 'both' as const,
            tag: 'Real stories', accentHex: '#C8862B', gridClass: 'md:col-span-3',
            iconBg: 'bg-amber-100 dark:bg-amber-900/30', iconColor: 'text-amber-700 dark:text-amber-300',
            accentBarColor: 'bg-amber-500', tagBg: 'bg-amber-100 dark:bg-amber-900/30', tagText: 'text-amber-700 dark:text-amber-400',
            hoverBorder: 'hover:border-amber-400/50 dark:hover:border-amber-500/40',
            component: <HowTheyDidIt uid={user?.uid} studentSubjects={subjectProfile?.subjects.map(s => s.subjectName)} />,
        },
        {
            id: 'your-possible-life', title: 'Your Possible Life', description: 'Explore real careers, ordinary working days, pay and routes — then save possibilities worth testing.', icon: Sunrise, needsProfile: true,
            curriculum: 'senior' as const,
            tag: 'Career Discovery', accentHex: '#2E6E8E', gridClass: 'md:col-span-3',
            iconBg: 'bg-sky-100 dark:bg-sky-900/30', iconColor: 'text-sky-700 dark:text-sky-300',
            accentBarColor: 'bg-sky-500', tagBg: 'bg-sky-100 dark:bg-sky-900/30', tagText: 'text-sky-700 dark:text-sky-400',
            hoverBorder: 'hover:border-sky-400/50 dark:hover:border-sky-500/40',
            component: subjectProfile ? <YourPossibleLife uid={user!.uid} profile={subjectProfile} /> : null,
        },
    ];

    const [activeFilter, setActiveFilter] = useState<'all' | 'understand' | 'practice' | 'plan' | 'track'>('all');
    const [toolQuery, setToolQuery] = useState('');
    const recommendationStorageKey = `nextstepuni:launchpad-recommendation:${user?.uid ?? 'guest'}`;
    const [toolRecommendation, setToolRecommendation] = useState<ToolRecommendation | null>(null);

    const TOOL_CATEGORIES: Record<string, 'understand' | 'practice' | 'plan' | 'track'> = {
        'mark-bank': 'practice',
        'listening-studio': 'practice',
        'cao-simulator': 'understand',
        'future-finder': 'understand',
        'planner': 'plan',
        'war-room': 'plan',
        'comeback': 'plan',
        'points-passport': 'track',
        'journey': 'track',
        'exam-reps': 'plan',
        'college-compass': 'plan',
        'catch-up-lane': 'plan',
        'paper-trail': 'understand',
        'topic-atlas': 'understand',
        'diagram-vault': 'understand',
        'answer-architect': 'understand',
        'definition-drill': 'understand',
        'coursework-companion': 'understand',
        'command-word-reflex': 'understand',
        'oral-trainer': 'understand',
        'examiners-chair': 'understand',
        'how-they-did-it': 'understand',
        'future-finder-revamped': 'understand',
        'your-possible-life': 'understand',
    };

    // Curriculum gating (Phase 4): JC users only see tools tagged 'both'
    // or 'junior'. Senior users see everything (incl. tools without a tag).
    // (curriculumLevel itself is now declared above the tools array.)
    // Workshop (WIP) tools — parked out of the main grid but still openable via
    // the sidebar Workshop page's deep-links (currentTool lookup is unfiltered).
    const WIP_TOOL_IDS = new Set(['diagram-vault', 'answer-architect', 'definition-drill', 'oral-trainer', 'examiners-chair']);
    const curriculumVisibleTools = tools.filter(t => {
      // Old CAO Simulator URLs and module links remain valid, but the duplicate
      // tile is removed now that all of its capability lives in Points Passport.
      if (t.id === 'cao-simulator') return false;
      // Syllabus X-Ray is now Subject Coverage inside War Room. Keep the alias
      // openable for old links, but never advertise a duplicate product tile.
      if (t.id === 'syllabus-xray') return false;
      if (WIP_TOOL_IDS.has(t.id)) return false;
      // Tools that have left the app for now (leavingTools.ts): no door on the list, in its categories, in
      // Meet the tools or Help me choose. Each still opens from its own address.
      if (isLeavingTool(t.id)) return false;
      const tag = t.curriculum ?? 'senior';
      const okCurriculum = tag === 'both' || tag === curriculumLevel;
      // Tools flagged `seniorYearsOnly` must ALSO be an active senior year
      // (TY/5th/6th) — this is what excludes graduated users, who still
      // resolve to the 'senior' curriculum level. JC users are already
      // excluded by okCurriculum above.
      const okYear = !(t as { seniorYearsOnly?: boolean }).seniorYearsOnly || isActiveSeniorYear(user?.yearGroup);
      return okCurriculum && okYear;
    });

    const filteredTools = curriculumVisibleTools.filter(tool =>
        (activeFilter === 'all' || TOOL_CATEGORIES[tool.id] === activeFilter || (mobileAppDesign && activeFilter === 'practice' && PRACTICE_TOOL_IDS.has(tool.id)))
        && matchesToolSearch(tool, toolQuery),
    );
    const recommendationAvailableToolIds = curriculumVisibleTools
      .filter(tool => !tool.needsProfile || Boolean(subjectProfile))
      .map(tool => tool.id);
    const recommendationAvailableToolIdsKey = recommendationAvailableToolIds.join('|');

    useEffect(() => {
      if (activeTool || isDemo) return;
      trackProgrammeExposures(recommendationAvailableToolIds);
    }, [activeTool, isDemo, recommendationAvailableToolIdsKey]);

    useEffect(() => {
      try {
        const stored = window.localStorage.getItem(recommendationStorageKey);
        if (!stored) {
          setToolRecommendation(null);
          return;
        }
        const parsed = JSON.parse(stored) as ToolRecommendation;
        const stillAvailable = recommendationAvailableToolIdsKey.split('|').includes(parsed.toolId);
        setToolRecommendation(stillAvailable ? parsed : null);
        if (!stillAvailable) window.localStorage.removeItem(recommendationStorageKey);
      } catch {
        setToolRecommendation(null);
        if (mobileAppDesign) {
          try { window.localStorage.removeItem(recommendationStorageKey); } catch { /* Keep the in-memory recommendation available in private browsing. */ }
        } else window.localStorage.removeItem(recommendationStorageKey);
      }
      // The visible catalogue can change with the student's curriculum/year.
      // The ids string is stable; tool records include JSX and are rebuilt.
    }, [recommendationStorageKey, recommendationAvailableToolIdsKey, mobileAppDesign]);

    const handleRecommendationChange = useCallback((next: ToolRecommendation | null) => {
      setToolRecommendation(next);
      const persist = () => {
        if (next) window.localStorage.setItem(recommendationStorageKey, JSON.stringify(next));
        else window.localStorage.removeItem(recommendationStorageKey);
      };
      if (mobileAppDesign) {
        try { persist(); } catch { /* Storage is optional; the guide still works in memory. */ }
      } else persist();
    }, [recommendationStorageKey, mobileAppDesign]);

    const currentTool = tools.find(t => t.id === activeTool);

    // Links between tools open in place (launchpad/openInPlace.ts): a Mark Bank card's "Open original
    // paper" and "In the Topic Atlas", a Topic Atlas question's "Practise these parts in the Mark Bank".
    // The practice run a card's link left stays mounted, out of sight and exactly as it was, until Back
    // (or the sidebar's Mark Bank) brings it back. A practice opened by a link while a run waits is a
    // Mark Bank of its own, above it; each run leaves when the student leaves it some other way.
    const [markBankRuns, setMarkBankRuns] = useState<{ key: string; parked: boolean }[]>([]);
    const activeToolRef = useRef(activeTool);
    activeToolRef.current = activeTool;
    const openInPlace = useCallback((href: string) => {
      // A link to a tool shut to this student does nothing; the student stays where they are.
      let linked: string | null = null;
      try { linked = new URL(href, 'https://app.invalid').searchParams.get('tool'); } catch { /* Not a tool link. */ }
      if (toolClosedForCycle(linked, user?.curriculumLevel)) return;
      const tool = holdLinkInPlace(href);
      if (!tool) return;
      setMarkBankRuns(runs => {
        if (activeToolRef.current === 'mark-bank') {
          const top = runs[runs.length - 1];
          return top ? [...runs.slice(0, -1), { ...top, parked: true }] : [{ key: 'mark-bank', parked: true }];
        }
        return tool === 'mark-bank' && runs.some(run => run.parked) ? [...runs, { key: `mark-bank-${runs.length + 1}`, parked: false }] : runs;
      });
      setActiveTool(tool);
    }, [setActiveTool, user?.curriculumLevel]);
    useEffect(() => {
      setMarkBankRuns(runs => {
        if (!runs.length) return runs;
        if (!activeTool) return [];
        if (activeTool === 'mark-bank') {
          const top = runs[runs.length - 1];
          return top.parked ? [...runs.slice(0, -1), { ...top, parked: false }] : runs;
        }
        const waiting = runs.filter(run => run.parked);
        return waiting.length === runs.length ? runs : waiting;
      });
    }, [activeTool]);
    const markBankTool = tools.find(t => t.id === 'mark-bank');
    const shownRunKey = activeTool === 'mark-bank' ? markBankRuns[markBankRuns.length - 1]?.key ?? 'mark-bank' : null;
    const markBankAway = (away: boolean) => (React.isValidElement(markBankTool?.component)
      ? React.cloneElement(markBankTool.component as React.ReactElement<{ away?: boolean }>, { away })
      : null);
    const toolLoading = <LoadingSpinner variant="compact" placement="panel" label={getToolLoadingLabel(activeTool, user?.curriculumLevel)} />;
    // One list of keyed siblings, so a run keeps its place in React as it goes out of sight and back.
    const toolSlots = [
      ...markBankRuns.filter(run => run.parked && run.key !== shownRunKey).map(run => (
        <ToolErrorBoundary key={run.key} toolName="Mark Bank" onBack={() => nav.navigateToInnovationZone()}>
          <Suspense fallback={null}>{markBankAway(true)}</Suspense>
        </ToolErrorBoundary>
      )),
      <ToolErrorBoundary
        key={shownRunKey ?? currentTool?.id}
        toolName={currentTool?.title ?? 'this tool'}
        onBack={() => nav.navigateToInnovationZone()}
      >
        <Suspense fallback={toolLoading}>
          {shownRunKey ? markBankAway(false) : currentTool?.component}
        </Suspense>
      </ToolErrorBoundary>,
    ];
    const toolTitle = currentTool ? MOBILE_TOOL_TITLES[currentTool.id] ?? currentTool.title : 'The Launchpad';
    const toolEyebrow = currentTool ? MOBILE_TOOL_EYEBROWS[currentTool.id] ?? TOOL_CHROME[currentTool.id]?.eyebrow ?? 'Your next move' : 'Your next move';
    const toolArtwork = (activeTool === 'syllabus-xray' ? 'war-room' : activeTool ?? 'meet-tools') as ToolIconKey;
    // A tool's one Back: back a step inside the tool when it has one open,
    // else to where you came from (the app's one Back), else the Launchpad.
    const toolLeave = activeTool ? { kind: 'back' as const, onPress: nav.goBack, label: 'Back' } : undefined;
    // A tool with pages of its own names the page it is on (toolBar.ts); the
    // bar then carries its one action, or nothing, where the drawing sat.
    const [toolBar, setToolBar] = useState<ToolBarState | null>(null);
    const phoneList = phone && !activeTool;
    const toolBarAction = phoneList
      ? <IconButton label="Find a tool" onClick={() => setFindingTool(true)} icon={<Glyph icon={Search} />} />
      : toolBar?.onSearch
      ? <IconButton label={toolBar.searchLabel ?? 'Search'} onClick={toolBar.onSearch} icon={<Glyph icon={Search} />} />
      : undefined;
    // Where each tool on the list stands for this student: the same on every device.
    const toolDoor = (tool: { id: string; needsProfile: boolean }) => ({
      pending: tool.needsProfile && !profileLoaded,
      locked: tool.needsProfile && profileLoaded && !subjectProfile,
      recommendation: gcRecommendations[tool.id] ? gcRecommendations[tool.id].fromName || 'your counsellor' : undefined,
    });
    const phoneTools = phoneList ? curriculumVisibleTools.map(tool => ({ id: tool.id, title: tool.title, description: tool.description, tag: tool.tag, ...toolDoor(tool) })) : [];
    const openPhoneTool = (id: string) => {
      setFindingTool(false);
      const tool = curriculumVisibleTools.find(item => item.id === id);
      if (tool) handleToolClick(tool.id, tool.needsProfile);
    };
    const launchpadGuide = (
      <LaunchpadGuidance compact chooseOnly={phone}
        tools={curriculumVisibleTools.map(tool => ({
          id: tool.id,
          title: tool.title,
          description: tool.description,
          tag: tool.tag,
          needsProfile: tool.needsProfile,
        }))}
        availableToolIds={recommendationAvailableToolIds}
        recommendation={toolRecommendation}
        onRecommendationChange={handleRecommendationChange}
        onOpenTool={handleToolClick}
      />
    );
    // One column for the bar and the page under it (a bar spans the same width as its page): on a laptop the
    // frame's laptop page, else the tool's own column as before.
    const laptopPage = !mobileAppDesign && LAPTOP_PAGE_TOOLS.has(activeTool ?? 'catalogue');
    const toolColumn = laptopPage ? 'frame-laptop-page' : WIDE_TOOLS.has(activeTool ?? '') ? 'max-w-[1140px]' : 'max-w-4xl';

  return (
    <div
      className={`${mobileAppDesign ? 'mobile-editorial ' : ''}${!activeTool || LP7_COLUMN_TOOLS.has(activeTool) ? 'lp7-host ' : ''}${activeTool === 'paper-trail' ? 'paper-trail-host ' : ''}${activeTool === 'mark-bank' ? 'mark-bank-host ' : ''}${activeTool === 'listening-studio' ? 'ls7-host ' : ''}product-shell launchpad-shell min-h-screen bg-[var(--surface-canvas)] transition-colors duration-500 ${activeTool && LP7_COLUMN_TOOLS.has(activeTool) ? 'overflow-x-clip' : 'overflow-x-hidden'} relative flex flex-col items-center pb-36 md:pb-24 pt-[calc(53px+var(--safe-top))] ${mobileAppDesign ? '' : 'md:pt-[73px]'}`}
      // Fixed header at top is ~80px tall (back button + eyebrow + title) + safe-area-inset-top.
      // The journey/war-room tools historically had a smaller header offset (pt-14)
      // which left content peeking out behind the bar. Use the same generous offset
      // for every tool so nothing slides under the fixed banner.
    >

      {/* The one top bar (navigation.md, "Top bar"): a tool is a page, so its
          one Back is top left and returns to where you came from; the
          Launchpad is a place and has none. The family over the name, centred
          on a phone with the tool's drawing at the right; at the left beside
          Back on a laptop, with no drawing (Alex, 26 Nov 2026). An iPad has the
          phone's bar (the device decides the design, hooks/useMobileAppDesign.ts),
          so its column and the page's top follow the phone's too, status bar
          included: a laptop's 73px left a line under the bar on an iPad. */}
      <div data-student-page-header
        className="lp-navigation-header frame-top z-[60] bg-[var(--surface-canvas)] pl-[var(--safe-left)] pr-[var(--safe-right)]"
      >
        <div className={`lp-navigation-column mx-auto w-full ${laptopPage || mobileAppDesign ? '' : 'md:px-6'} ${toolColumn}`}>
          <TopBar tool ruled leave={toolLeave} over={toolBar?.over ?? toolEyebrow} title={toolBar?.title ?? toolTitle}
            art={toolBar || phoneList ? undefined : activeTool && WORKSHOP_TOOLS_WITHOUT_ART.has(activeTool) ? undefined : activeTool ? <ToolArtwork tool={toolArtwork} /> : LAUNCHPAD_ART} action={toolBarAction} />
        </div>
      </div>

      {/* Tools that lay out their own work surface. `max-w-4xl` gives 848px of
          usable width, which is a reading column, not a desk: Mark Bank puts a
          question and its marking scheme side by side and needs 1092px. Tools
          listed here also own their top spacing, so `pt-16` comes off. */}
      <main data-tool={activeTool ?? 'catalogue'} className={`${activeTool === 'journey' ? '' : 'launchpad-approved'} ${activeTool && (WORKSHOP_TOOLS_WITHOUT_ART.has(activeTool) || activeTool === 'future-finder') ? 'ws7-tool' : ''} relative z-10 w-full flex-grow ${laptopPage || activeTool === 'paper-trail' || activeTool === 'mark-bank' || activeTool === 'listening-studio' ? '' : 'px-4 sm:px-6'} ${toolColumn} ${activeTool === 'paper-trail' || activeTool === 'journey' || activeTool === 'war-room' || activeTool === 'college-compass' || WIDE_TOOLS.has(activeTool ?? '') || phoneList ? 'pt-0' : 'pt-6 md:pt-16'}`}>
         {/* The grid and the open tool swap at once and the new one fades in over 150ms
             (--ease-out). Framer's default 0.3s exit fade ran under mode="wait" before the
             tool began to load, and again on Back. */}
         <AnimatePresence mode="wait">
            {!activeTool ? (
                <MotionDiv
                    key="tool-grid"
                    initial={{ opacity: 0 }}
                    animate={{ opacity: 1 }}
                    exit={TOOL_SWAP_EXIT}
                    transition={TOOL_SWAP_ENTER}
                >
                    {phone ? <>
                      <PhoneLaunchpad tools={phoneTools} guide={launchpadGuide} dealer={LAUNCHPAD_ART} onOpen={openPhoneTool} />
                      {findingTool && <LaunchpadToolSearch tools={phoneTools} onOpen={openPhoneTool} onClose={() => setFindingTool(false)} />}
                    </> : (
                    <div className="lp7-catalogue">
                    {/* Inline points panel — replaces the old PointsExplainer modal */}
                    <PointsPanel open={showPointsPanel} onHide={hidePointsPanel} />

                    {/* The opening words; on a laptop the card dealer stands beside them at a real
                        size, and "A place to start" is gone (Alex, 26 Nov 2026). */}
                    <div className="lp7-intro">
                      <div className="lp7-intro-copy">
                        <p className="lp7-lead">{mobileAppDesign ? 'Find the right tool for the task.' : 'Find the right tool for the task in front of you.'}</p>
                        {launchpadGuide}
                      </div>
                      <ThemeArtwork className="lp7-dealer" src={LAUNCHPAD_ART} transparentBackground alt="" />
                    </div>

                    {/* The search, the categories in one menu (it applies at once) and How points work. */}
                    <div className="lp7-find">
                      <SearchField label="Find a tool or task" placeholder="Find a tool or task" value={toolQuery} onChange={event => setToolQuery(event.target.value)} />
                      <Menu label="Launchpad categories" className="lp7-cat" value={activeFilter} options={[...CATEGORY_OPTIONS]} onChange={next => setActiveFilter(next)} />
                      <TextButton tone="quiet" className="lp7-points" onClick={togglePointsPanel} aria-expanded={showPointsPanel}>
                        <Glyph icon={CircleHelp} size={20} />How points work
                      </TextButton>
                    </div>
                    {<p className={toolQuery.trim() ? 'lp7-status' : 'sr-only'} role="status">{filteredTools.length} {filteredTools.length === 1 ? 'tool' : 'tools'}{toolQuery.trim() ? ' match your search' : ''}</p>}

                    {/* No tool in this search or category. Junior Cycle students are told so in a
                        second line, as on today's laptop. */}
                    {filteredTools.length === 0 && <div className="lp7-empty">
                      <h2 className="t-heading">No matching tools.</h2>
                      <p className="t-sub">Try another task, or see all the tools available for your year.</p>
                      {!mobileAppDesign && curriculumLevel === 'junior' && <p className="t-sub">No tools in this category for Junior Cycle yet. Try a different category, or hit "All" to see the tools we have ready for you — including Command-Word Reflex, the Spaced Repetition Timetable and the Comeback Engine.</p>}
                      <TextButton onClick={() => { setToolQuery(''); setActiveFilter('all'); }}>Show all tools</TextButton>
                    </div>}

                    <ul className="lp7-tools" aria-label="Tools">
                      {[...filteredTools].sort((a,b) => { const order = ['planner','paper-trail','future-finder-revamped','mark-bank','listening-studio','war-room','your-possible-life','comeback','points-passport','college-compass','catch-up-lane','topic-atlas','command-word-reflex','how-they-did-it','future-finder','journey']; return order.indexOf(a.id) - order.indexOf(b.id); }).map(tool => {
                        const { pending, locked, recommendation } = toolDoor(tool);
                        return <li key={tool.id}><LaunchpadToolCard tool={tool.id as ToolIconKey} title={tool.title} description={tool.description} pending={pending} locked={locked} recommendation={recommendation} onClick={() => handleToolClick(tool.id, tool.needsProfile)} /></li>;
                      })}
                    </ul>
                    </div>
                    )}
                </MotionDiv>
            ) : (
                <MotionDiv
                    key="active-tool"
                    initial={{ opacity: 0 }}
                    animate={{ opacity: 1 }}
                    exit={TOOL_SWAP_EXIT}
                    transition={TOOL_SWAP_ENTER}
                >
                    {/* No black card when a tool opens, on any device (Alex, 24 Nov 2026): the
                        shell draws no masthead, and a tool's own ToolMasthead draws nothing
                        (it keeps only its children). The tool's name is in the one bar. */}
                    <ToolIntroductionContext.Provider value>
                    <ToolBarContext.Provider value={setToolBar}>
                    <InnovationDataProvider uid={user?.uid} subjectProfile={subjectProfile}>
                        <OpenInPlaceContext.Provider value={openInPlace}>
                            {toolSlots}
                        </OpenInPlaceContext.Provider>
                    </InnovationDataProvider>
                    </ToolBarContext.Provider>
                    </ToolIntroductionContext.Provider>
                </MotionDiv>
            )}
        </AnimatePresence>
      </main>

      {/* Subject Onboarding Modal */}
      <AnimatePresence>
        {showOnboarding && user && (
          <SubjectOnboarding
            user={user}
            existingProfile={subjectProfile || undefined}
            onComplete={handleOnboardingComplete}
            onClose={() => { setShowOnboarding(false); setPendingToolId(null); }}
          />
        )}
      </AnimatePresence>

      {/* Reflection Modal — kept for backwards compat but no longer triggered */}

      {/* Study Journal Modal */}
      <StudyJournalModal
        isOpen={showJournal}
        onClose={() => setShowJournal(false)}
        reflections={reflections}
      />


    </div>
  );
};
export default InnovationZone;
