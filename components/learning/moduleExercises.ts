/**
 * @license
 * SPDX-License-Identifier: Apache-2.0
 *
 * "3 things to try" on a module's title page (the agreed board for reading a module on a phone, 26 Nov 2026:
 * "About 4–6 min · 5 steps · 3 things to try").
 *
 * A thing to try is an exercise inside the module's steps: a part where the student does something and the
 * page answers what they did (moves sliders that change a result, sorts or classifies, rewrites a thought,
 * fills in a plan, takes a short quiz, runs a simulator). Not counted: the commitment line at the end of a
 * module, reading aids, charts that only show (a "Reveal" button, a switch between two fixed pictures), a
 * breathing timer, a tick list that leads nowhere. The board's own module, Controlling the Controllables,
 * has three by this rule, as drawn.
 *
 * Counted by reading every module on 2 December 2026, exercise by exercise; each one is named here so the
 * number can be checked (test/moduleExercises.test.ts fails when a named exercise is no longer in its
 * module's file, or a module has no entry). An exercise shown only in the full reading mode is in `fullOnly`,
 * so the essentials mode's number is true too. A module with none shows no such line; subject modules have
 * no exercises.
 */
export interface ModuleExercises {
  /** The module's file in components/ (checked by the test against moduleRegistry.ts). */
  file: string;
  /** Each exercise: its component as the module's file renders it, or the name on its exercise sheet. */
  parts: string[];
  /** Those of `parts` that the essentials reading mode leaves out. */
  fullOnly?: string[];
}

export const MODULE_EXERCISES: Record<string, ModuleExercises> = {
  'affirming-values-protocol': { file: 'AffirmingValuesModule', parts: ['ValuesSelector'] },
  'agency-protocol': { file: 'AgencyProtocolModule', parts: ['ProgramDestination', 'MindsetSorter', 'BranchingScenario', 'MentalSuspensionSystem', 'PreDriveChecklist'], fullOnly: ['BranchingScenario'] },
  'agency-architecture-protocol': { file: 'AgencyArchitectureModule', parts: ['AttributionMapper', 'AttributionSorter', 'AttributionReframeDrill'] },
  'answer-engineering-protocol': { file: 'AnswerEngineeringModule', parts: ['PEELBuilder', 'StackBuilder', 'ShapeQuiz'] },
  'applied-sciences-protocol': { file: 'AppliedSciencesModule', parts: [] },
  'best-possible-self-protocol': { file: 'BestPossibleSelfModule', parts: ['WOOPPlanner'] },
  'bimodal-brain-protocol': { file: 'BimodalBrainModule', parts: ['IncubationExercise'] },
  'reframing-catastrophic-thoughts-protocol': { file: 'CatastrophicThinkingModule', parts: ['ThoughtRecord', 'DownwardArrowDrill', 'PassengersOnBus'] },
  'cognitive-endurance-protocol': { file: 'CognitiveEnduranceModule', parts: ['SleepCycleArchitect'] },
  'controllable-variables-protocol': { file: 'ControllableVariablesModule', parts: ['CognitiveImpairmentClock'] },
  'digital-distraction-protocol': { file: 'DigitalDistractionModule', parts: ['AttentionDeficitCalculator'] },
  'effective-struggle-protocol': { file: 'EffectiveStruggleAndGrowthModule', parts: ['StairsEscalator', 'CognitiveLoadBalancer', 'ScenarioDiagnosis'] },
  'elaborative-interrogation-protocol': { file: 'ElaborativeInterrogationModule', parts: ['WhyChainBuilder'] },
  'emotional-intelligence-protocol': { file: 'EmotionalIntelligenceModule', parts: ['ArousalReappraisal'] },
  'exam-crisis-management-protocol': { file: 'ExamCrisisManagementModule', parts: ['CognitionShiftVisualizer', 'CrisisScenarioTrainer'] },
  'exam-hall-strategies-protocol': { file: 'ExamHallStrategiesModule', parts: ['DumpSheetBuilder', 'TriageSimulator', 'OrderOfAttackOptimizer', 'MPMCalculator'] },
  'game-day-protocol': { file: 'GameDayModule', parts: ['ChallengeThreatSimulator', 'CircadianShifter', 'TaperPlanner', 'PreExamMealBuilder', 'CognitiveWarmup'] },
  'growth-mindset-protocol': { file: 'GrowthMindsetModule', parts: ['MindsetDiagnostic', 'ReframeChallenge', 'FeedbackTranslator'] },
  'hope-protocol': { file: 'HopeProtocolModule', parts: ['HopeDiagnostic', 'DopamineDial', 'HopeMap'] },
  'illusion-of-competence-protocol': { file: 'IllusionOfCompetenceModule', parts: ['ForgettingCurveSimulator', 'FeynmanExplainer'] },
  'mastering-foreign-languages-protocol': { file: 'LanguageMasteryModule', parts: ['OralBlueprintSliders', 'ParagraphSorter'] },
  'learning-math-protocol': { file: 'LearningMathModule', parts: ['PaperPredictorGame', 'PartialCreditCalculator', 'ProblemSorter', 'ErrorLog'] },
  'leaving-cert-strategy-protocol': { file: 'LeavingCertStrategyModule', parts: ['ExamDayTimelineBuilder'] },
  'linking-study-future-goals-protocol': { file: 'LinkingStudyFutureGoalsModule', parts: ['WhyBotherAudit'] },
  'marking-scheme-decoder-protocol': { file: 'MarkingSchemeDecoderModule', parts: ['MarkTypeClassifier'] },
  'mastering-active-recall-protocol': { file: 'MasteringActiveRecallModule', parts: [] },
  'mastering-business-protocol': { file: 'MasteringBusinessModule', parts: ['ABQAnswerScaffold'] },
  'mastering-english-protocol': { file: 'MasteringEnglishModule', parts: ['ShowDontTellConverter'] },
  'mastering-interleaving-protocol': { file: 'MasteringInterleavingModule', parts: ['ProblemTypeSpotter', 'RetrospectiveRevisionLog'] },
  'mastering-spaced-repetition-protocol': { file: 'MasteringSpacedRepetitionModule', parts: ['ForgettingCurveVisualizer', 'OptimalScheduleCalculator'] },
  'mastering-the-creatives-protocol': { file: 'MasteringTheCreativesModule', parts: ['DeliberatePracticeWheel'] },
  'mastering-the-humanities-protocol': { file: 'MasteringTheHumanitiesModule', parts: ['HistoryGrader', 'SRPBuilder'] },
  'mastering-the-sciences-protocol': { file: 'MasteringTheSciencesModule', parts: ['KeywordPrecisionTester', 'CurlyArrowDrill'] },
  'mental-modelling-protocol': { file: 'MentalModellingModule', parts: [] },
  'neuroplasticity-protocol': { file: 'NeuroplasticityProtocolModule', parts: ['DesirePathMaker'] },
  'points-optimization-protocol': { file: 'PointsOptimizationModule', parts: ['GradeWaterfall', 'MathsBonusVisualizer', 'SynergyMap', 'SurplusCalculator', 'PortfolioOptimizer'] },
  'procrastination-protocol': { file: 'ProcrastinationModule', parts: ['ProcrastinationEquation', 'CircuitBreaker', 'IfThenAutopilot'] },
  'reframing-progress-protocol': { file: 'ReframingProgressModule', parts: ['KanbanBoard', 'RetrospectiveLog'] },
  'reverse-engineering-protocol': { file: 'ReverseEngineeringModule', parts: ['BackwardDesignSorter'] },
  'self-efficacy-protocol': { file: 'SelfEfficacyModule', parts: ['EfficacyRadar', 'RoleModelSelector', 'IcebergInteractive'] },
  'strategic-advantage-protocol': { file: 'StrategicAdvantageModule', parts: ['NarrativeSwitcher', 'AgencyCommunionBalancer', 'RedemptionStory'] },
  'autodidact-engine-protocol': { file: 'TheAutodidactsEngineModule', parts: ['SplitPageSimulator', 'FourHighlighterAudit'] },
  'cognitive-architecture-protocol': { file: 'TheCognitiveArchitectureModule', parts: ['ChunkingChallenge', 'WorkingMemorySimulator'] },
  'cognitive-load-protocol': { file: 'TheCognitiveLoadModule', parts: ['WorkingMemoryDemo'] },
  'context-effect-protocol': { file: 'TheContextEffectModule', parts: ['ContextCueExplorer', 'TaskEnvironmentMatcher', 'StudyLocationPlanner'] },
  'grammar-of-grit-protocol': { file: 'TheGrammarOfGritModule', parts: ['ExplanatoryStyleQuiz', 'ThoughtReframer'] },
  'implementation-protocol': { file: 'TheImplementationProtocolModule', parts: ['IfThenPlanBuilder'] },
  'learning-radar-protocol': { file: 'TheLearningRadarModule', parts: ['CalibrationQuiz', 'TrafficLightAudit', 'PredictionTracker'] },
  'myelin-manual-protocol': { file: 'TheMyelinManualModule', parts: ['DeepPracticeSorter'] },
  'note-taking-paradox-protocol': { file: 'TheNoteTakingParadoxModule', parts: ['CornellNoteSimulator'] },
  'power-of-yet-protocol': { file: 'ThePowerOfYetModule', parts: ['YetReframe', 'BridgeBuilder', 'YetAudit'] },
  'praise-protocol': { file: 'ThePraiseProtocolModule', parts: ['PraiseDecoderGame', 'DweckExperimentSimulator'] },
  'science-of-making-mistakes-protocol': { file: 'TheScienceOfMakingMistakesModule', parts: ['AmygdalaHijackSimulator'] },
  'teaching-effect-protocol': { file: 'TheTeachingEffectModule', parts: ['ExplainItBackChallenge'] },
};

/** How many things to try the module has in this reading mode; 0 when it has none or is not listed. */
export function thingsToTry(moduleId: string, essentials: boolean): number {
  const entry = MODULE_EXERCISES[moduleId];
  if (!entry) return 0;
  return entry.parts.length - (essentials ? entry.fullOnly?.length ?? 0 : 0);
}

/** "3 things to try", "1 thing to try"; null when there is nothing to say. */
export function thingsToTryLabel(moduleId: string, essentials: boolean): string | null {
  const n = thingsToTry(moduleId, essentials);
  return n > 0 ? `${n} ${n === 1 ? 'thing' : 'things'} to try` : null;
}
