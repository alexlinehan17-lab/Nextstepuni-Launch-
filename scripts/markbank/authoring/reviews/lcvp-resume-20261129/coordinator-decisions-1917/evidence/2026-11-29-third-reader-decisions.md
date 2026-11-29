# Third reader decisions, 29 November 2026 (Link Modules)

Claude, as the independent third reader for the Claude coordinator, settled items 4, 5, 6 and 7 of Codex's
"2026-11-29 17:58 UTC — FOR COORDINATOR" list in STATUS.md. Every filing decision was made from the printed paper page
and the scheme page (PyMuPDF text layer; one scheme page rendered where the table layout mattered), not by majority.
No card, filing, branch or worktree was changed and no network request was made.

- **Heading list:** `data/atlasModel/headings.json` on origin/main 98fe2418c, subject `lcvp`, ten headings (the Topic
  Atlas exam-topic headings, CARD-STANDARD section 9).
- **Method codes:** from `scripts/atlas-model/askTopics.ts`. `r2` means two independent readers agreed. `r3` means
  a third reader settled a difference.
- **Page numbers:** PDF (physical) pages, with the printed page number in brackets where the two differ.
- **Evidence folder:** `REVIEW/2026-11-29-lcvp-source-counts/`.
- **"Live":** `scripts/atlas-model/filings/lcvp.json` on origin/main 98fe2418c.

| Short name | Heading id |
|---|---|
| Career Investigation | `link-modules-common-1-career-investigation` |
| Introduction to Working Life | `link-modules-common-1-introduction-to-working-life` |
| Job Seeking Skills | `link-modules-common-1-job-seeking-skills` |
| Work Placement | `link-modules-common-1-work-placement` |
| An Enterprise Activity | `link-modules-common-2-an-enterprise-activity` |
| Enterprise Skills | `link-modules-common-2-enterprise-skills` |
| Local Business Enterprises | `link-modules-common-2-local-business-enterprises` |
| Local Voluntary/Community Enterprises | `link-modules-common-2-local-voluntarycommunity-enterprises` |
| Audio Visual | `link-modules-common-audio-visual` |
| Case Study | `link-modules-common-case-study` |

## How independent each reading was
- **Item 5 (eleven cases), the three-ruling asks and the 2023 deferred C4(b) parts.** I printed only the question,
  the answer rows, the page numbers and the card's own topic (which is evidence). I read the pages and wrote my
  heading before opening any earlier reading.
- **Item 6, the 17 eight-live asks: not blind.** A script of mine printed `eight-live-boundaries/filing-review.json`
  in full by mistake, before I had read those pages. I then read every page and decided from it, but my "reading"
  for those 17 asks was not formed blind. Each entry below says so.
- **Live filings.** For consistency I compared live filings after forming each first reading, as the 19 November
  third reader did ("where a live card asks nearly the same thing, the same heading was used").

## How I read Section A asks (the recording)
This applies the coordinator's 19 November ruling 3 ("Audio Visual only where the ask is recall of the recording;
module content goes under its content heading") together with CARD-STANDARD section 9 ("two [headings] only when the
part's own answer needs both"):
- **Audio Visual alone:** the scheme's answers are particulars of the recording and the question names no module
  idea (2013 A3).
- **Content heading alone:** the scheme's answers hold without the recording, either general module knowledge or the
  student's own proposals (2012 A3, A6). Live precedent: 2020 A5 and A8(ii), the committee officers'
  responsibilities, Enterprise Skills, r3.
- **Content heading plus Audio Visual:** the question applies a module idea it names (job seeker, realistic career
  path, skill and quality in an interview, workplace health and safety, meaningful work placement) to a person in
  the recording, and the scheme's answers are that person's particulars. Live precedent, each decided by two readers
  (r2): 2017 A7, 2021 A6(i), 2023 A6, 2024 A4, 2024 A5. On main, 7 of the 103 Section A asks are filed this way.

## Counts

| Job | Asks | Settled | r2 | r3: agree reader 1 | r3: agree reader 2 | r3: both readers' headings together | Could not settle |
|---|---|---|---|---|---|---|---|
| Item 5: eleven older and deferred cases | 11 | 11 | 5 | 0 | 3 | 3 | 0 |
| Item 6: eight live boundaries | 17 | 17 | 6 | 1 | 6 (2 of them the C6(c) pair, see entry) | 4 | 0 |
| Item 6: three ruling boundaries | 8 | 8 | 4 | 2 | 2 | 0 | 0 |
| Item 6: 2023 deferred C4(b) | 3 | 3 | 3 | 0 | 0 | 0 | 0 |
| **Filing total** | **39** | **39** | **18** | **3** | **11** | **7** | **0** |
| Item 4: row-label repairs | 4 | 4 approved, 0 rejected | | | | | |
| Item 7: 2016 B2(a) notice | 1 | recommendation only | | | | | |

---

## Item 5: eleven older and deferred filing cases
Source: `filing-review/eleven-source-cases.json`.
- **The six Section A cases.** "Reader 1" and "reader 2" are the root and second readers of the 19 November recall
  re-reading (`REVIEW/2026-11-19-lcvp-recall-consistency/comparison.json`). Before the recall ruling, the two of them
  had agreed on a content heading for each of these asks (r2).
- **The five 2013 Section C asks.** The only earlier reading is the parent independent reading
  (`REVIEW/2026-11-19-lcvp-2013-independent/INDEPENDENT-READING.md`). It was later copied into
  `first-topic-proposals.json`, marked "Corroborated after parent conclusion; not blind". No second reading existed,
  so mine is the second reading.

**1. `lcvp-2010-cl-a5`**: paper `exampapers/2010/LC462CLP000EV.pdf` p4, scheme `markingschemes/2010/LC462CLP000EV.pdf` p4.
- **Printed:** "What are Michael's weaknesses as a job seeker?" (4 marks). The scheme gives 2 @ 2m (1 + 1) for six
  points:
  - CV not a good show case;
  - CV not updated;
  - "He has worked as an Architectural technician/ it is hard to get employment in the construction sector";
  - not willing to emigrate;
  - no personal contact with employers;
  - lacks employment experience.
- **My first reading:** Audio Visual. **Earlier:** reader 1 Job Seeking Skills; reader 2 Audio Visual.
- **Decision:** Job Seeking Skills + Audio Visual, `r3` (both readers' headings together).
- **Reason:** The question judges a person in the recording by an idea it names ("as a job seeker"). The answers are
  his particulars (architectural technician, construction, emigration) weighed against job-seeking practice (CV,
  employer contact, experience). The answer needs both, like live 2017 A7 (Cathal's interview feedback, Job Seeking
  Skills + Audio Visual, r2). Job Seeking Skills alone drops the recall; Audio Visual alone drops the judgement the
  question asks for. I moved from my first reading after checking that precedent.

**2. `lcvp-2012-cl-a3`**: paper `exampapers/2012/LC462CLP000EV.pdf` p3, scheme `markingschemes/2012/LC462CLP000EV.pdf` p5 [3].
- **Printed:** "Describe Dermot's role as a 'Project Manager'." (3 marks). The scheme gives 3 @ 1m for five points:
  plan and manage the restoration project; keep everything running smoothly; on time and on budget; everyone on site
  communicates; manages a large team.
- **My first reading:** Audio Visual. **Earlier:** reader 1 Introduction to Working Life; reader 2 Enterprise Skills.
- **Decision:** Enterprise Skills, `r3` (agrees with reader 2).
- **Reason:** Four of the five answers are what any project manager does, and they earn marks without the recording.
  So the part tests content, and my Audio Visual first reading fails. The subject files management duties under
  Enterprise Skills:
  - this sitting's A7 and A8 on Dermot's management (both readers);
  - live 2020 A5 and A8(ii) (r3).

  Introduction to Working Life fails: no answer concerns rights, conditions or the workplace itself.

**3. `lcvp-2012-cl-a6`**: paper p5, scheme p6 [4].
- **Printed:** "What could Dermot have done to reduce Tom's stress levels on this particular project?" (4 marks). The
  scheme gives 2 @ 2m (1 + 1) for: regular meetings from the beginning; "proper IT training from the outset + valid
  expansion"; a more realistic schedule; proper planning so revisions are kept to a minimum.
- **My first reading:** Audio Visual. **Earlier:** reader 1 Introduction to Working Life; reader 2 Enterprise Skills.
- **Decision:** Enterprise Skills, `r3` (agrees with reader 2).
- **Reason:** The answers are remedies the student proposes ("should have", "could have"), that is, management
  applied to the case, not recall of what the recording says. That is why my first reading fails. Introduction to
  Working Life fails because the answers are the manager's planning, meeting, training and scheduling actions.
  Enterprise Skills matches A3, A7 and A8 of the same sitting.

**4. `lcvp-2013-cl-a3`**: paper `exampapers/2013/LC462CLP000EV.pdf` p3, scheme `markingschemes/2013/LC462CLP000EV.pdf` p4 [2].
- **Printed:** "How does the Kilkenny Craft Trail benefit 'Stars by Night'?" (3 marks). The scheme gives 3 @ 1m for:
  artists help each other; tourist attraction increases trade; "Get good adverting on the Kilkenny Trail website".
- **My first reading:** Audio Visual. **Earlier:** reader 1 Local Business Enterprises; reader 2 Audio Visual.
- **Decision:** Audio Visual, `r3` (agrees with reader 2).
- **Reason:** The three answers are this trail's particulars as the recording gives them (its artists, its tourists,
  its website), and the question names no module idea. Local Business Enterprises fails: the general local-craft
  content is asked separately in A5 and A6, which both readers filed under Local Business Enterprises.

**5. `lcvp-2013-cl-c3a`**: paper p20, scheme p12 [10].
- **Printed:** "Outline the benefits of recreational facilities and organised activities for teenagers in local
  areas." (4 marks, 2 @ 2m (0, 2)).
- **My first reading:** Local Voluntary/Community Enterprises. **Earlier:** parent reading Local Voluntary/Community
  Enterprises.
- **Evidence:** card topic `lcvp-link-modules-1-2` (Local Voluntary/Community). The Atlas does not list 2013 C3;
  Codex reports a Work Placement fallback.
- **Decision:** Local Voluntary/Community Enterprises, `r2`.
- **Reason:** The answers are community benefits for local young people (staying out of trouble, socialising, meeting
  others, health). Nothing in the part concerns work placement, so the fallback is wrong for it.

**6. `lcvp-2013-cl-c3b`**: paper p20 (with the survey graph), scheme p12 [10].
- **Printed:** "Explain the steps involved in the successful completion of a survey." (6 marks, 3 @ 2m (1 + 1)). The
  steps: information required, target group, clear questions, when and where, gathering results, presenting results,
  using results.
- **My first reading:** Enterprise Skills. **Earlier:** parent reading Enterprise Skills.
- **Evidence:** card topic `lcvp-link-modules-1-0` (Enterprise Skills). The Atlas lists the twin 2025 C1 parts (c),(d)
  under Enterprise Skills (a questionnaire, and the factors for successful research, for a local group improving
  facilities for young people).
- **Decision:** Enterprise Skills, `r2`.
- **Reason:** The part tests how to run a survey, a research skill. This survey is a local-area (My Own Place) survey
  of teenagers, not the class enterprise's market research, so the 19 November market-research ruling (An Enterprise
  Activity) does not reach it. See the subject-wide note at the end.

**7. `lcvp-2013-cl-c3c`**: paper p21, scheme p13 [11].
- **Printed:** "Name a voluntary organisation or a community enterprise in your local area." (scheme: "Name of
  organisation. 1m").
- **My first reading:** Local Voluntary/Community Enterprises. **Earlier:** parent reading, the same.
- **Decision:** Local Voluntary/Community Enterprises, `r2`.
- **Reason:** It names the voluntary body; the card topic agrees.

**8. `lcvp-2013-cl-c3c-2`**: paper p21, scheme p13 [11].
- **Printed:** "Write a detailed account of the above body under four relevant headings." (8 marks; 4 @ 2m (1 + 1);
  "No Marks for headings"; aims, history, finances, staffing, marketing, future plans).
- **My first reading:** Local Voluntary/Community Enterprises. **Earlier:** parent reading, the same.
- **Decision:** Local Voluntary/Community Enterprises, `r2`.
- **Reason:** It is an account of that voluntary or community body; the card topic agrees.

**9. `lcvp-2013-cl-c6c`**: paper p30, scheme p17 [15].
- **Printed:** "Draft an email to the manager of a local business/community organisation inviting him/her to speak to
  the LCVP class." (7 marks). The scheme's "Summary of Marks" gives 1m each to: To, Subject Line, Opening, Purpose of
  email, Arrangements, Closing, Neatness/Presentation/Layout.
- **My first reading:** Enterprise Skills. **Earlier:** parent reading Enterprise Skills.
- **Evidence:** card topic Enterprise Skills. Codex reports that the Atlas gives two content headings for this
  question.
- **Decision:** Enterprise Skills, `r2`.
- **Reason:** All seven marks are for the parts and layout of a formal email, a communication skill. Nothing about
  the business or the organisation is tested. This matches:
  - live 2020 C5(c), an email briefing a guest speaker (Enterprise Skills on main);
  - this question's own C6(d), evaluating the visit-in (both 2013 readers chose Enterprise Skills).

**10. `lcvp-2023-cl-deferred-a4`**: paper `deferredexams/2023/LC462CLP000EV.pdf` p5, scheme `deferredmarkingschemes/2023/LC462CLP000EV.pdf` p4 [3].
- **Printed:** "Give three examples of how Odhran takes health and safety in the workplace seriously." (3 marks,
  3 x 1m). The answers: appropriate safety clothing; a health and safety statement for employees to read; training;
  a safe pass.
- **My first reading:** Audio Visual. **Earlier:** reader 1 Introduction to Working Life; reader 2 Audio Visual.
- **Decision:** Introduction to Working Life + Audio Visual, `r3` (both readers' headings together).
- **Reason:** The question applies an idea it names to what Odhran does in the recording. That idea, workplace
  health and safety, is Introduction to Working Life content (live 2026 C1(d), an employer's health and safety
  obligations, is filed there). The answers are Odhran's practices, so the answer needs both, as live 2023 A6 for the
  same two people (Work Placement + Audio Visual, r2). I moved from my first reading after checking that precedent.

**11. `lcvp-2023-cl-deferred-a6`**: deferred paper p6, deferred scheme p5 [4].
- **Printed:** "How does Odhran ensure that Molly's work placement is meaningful? Give reasons for your answers." (6
  marks, 3 x 2m (0/2)). The answers: training/IT package; sits in on project team meetings; site visits; regular
  feedback; a mentor.
- **My first reading:** Audio Visual. **Earlier:** reader 1 Work Placement; reader 2 Audio Visual.
- **Decision:** Work Placement + Audio Visual, `r3` (both readers' headings together).
- **Reason:** This is the June 2023 A6 question with "will" changed to "does" (June scheme
  `markingschemes/2023/LC462CLP000EV.pdf` p5). Live `lcvp-2023-cl-a6` is filed Work Placement + Audio Visual (r2).
  Same ask, same heading (coordinator ruling 6, 19 November). The answers are Odhran's particulars (IT package,
  project meetings, site visits), judged by the work-placement idea the question names.

---

## Item 6: filings for the eleven approved live splits

### Eight live boundaries: 17 asks (`eight-live-boundaries/filing-review.json`). NOT BLIND: see the independence note above.
"Reader 1" and "reader 2" are `firstReaderHeadingIds` and `secondReaderHeadingIds` (the full-sitting census root and
second readers).

**12–13. `lcvp-2015-cl-c1a` (name, 2) and `lcvp-2015-cl-c1a-2` (outline, 2)**: paper `exampapers/2015/LC462CLP000EV.pdf` p14, scheme p8 [6].
- **Printed:** "Name and give a brief outline of an LCVP activity that involved planning." (scheme: "Name 2m",
  "Outline of activity 2m (1 + 1)").
- **My reading:** An Enterprise Activity for both. **Earlier:** reader 1 Enterprise Skills; reader 2 An Enterprise
  Activity.
- **Live:** An Enterprise Activity (xa); C1(b) to (d) are also An Enterprise Activity.
- **Decision:** An Enterprise Activity, `r3` for both (agrees with reader 2).
- **Reason:** Both parts ask the student to name and describe an activity they planned. The question goes on to the
  benefits of planning it, research methods and evaluation, which is the planning cycle of an activity (the Action
  Plan) and the An Enterprise Activity unit. Enterprise Skills fails: neither part asks about planning as a skill.

**14. `lcvp-2016-cl-b2a`**: paper `exampapers/2016/LC462CLPO00EV.pdf` p8 (case) and p10, scheme p6 [4].
- **Printed:** "(i) Outline what benefits he/she can bring to the committee." (2 @ 1m: skills/expertise,
  donations/fundraising, grants, ...).
- **My reading:** Local Voluntary/Community Enterprises. **Earlier:** both readers the same. **Live:** the same (r2).
- **Decision:** Local Voluntary/Community Enterprises, `r2`.
- **Reason:** What a stakeholder brings to a community development committee. The answers are general, not recall of
  the case.

**15. `lcvp-2016-cl-b2aii`**: the same pages.
- **Printed:** "(ii) Give two benefits to this stakeholder of becoming involved with the committee." (2 @ 2m (1 + 1)).
- **My reading:** Local Voluntary/Community Enterprises. **Earlier:** both readers the same.
- **Decision:** Local Voluntary/Community Enterprises, `r2`.
- **Reason:** Benefits of taking part in a community committee.

**16–17. `lcvp-2017-cl-a5` (YES/NO, 1) and `lcvp-2017-cl-a5-2` (justification, 3)**: paper `exampapers/2017/LC462CLPO00EV.pdf` pp4–5, scheme `markingschemes/2017/LC462CLP000EV.pdf` p4 [2].
- **Printed:** "Do you believe that Cathal has a realistic career path thought out for himself? Why?" The scheme gives
  YES/NO 1m and Justification 3 @ 1m for: aware of his strengths/has blog/loves gaming/DCG/experience; keen to do a
  games development course; aware of competition; technology always changing; costs.
- **My reading:** Career Investigation + Audio Visual for both. **Earlier:** reader 1 Audio Visual; reader 2 Career
  Investigation. **Live:** Audio Visual (r1).
- **Decision:** Career Investigation + Audio Visual, `r3` for both (both readers' headings together).
- **Reason:** The question judges a person in the recording by an idea it names: a realistic career path (his own
  strengths, the education route, the career's challenges). The answers are Cathal's particulars, so the answer needs
  both, like live 2017 A7 from the same recording (Job Seeking Skills + Audio Visual, r2). The 1-mark verdict asks
  the same judgement as its justification, so it takes the same headings.
- **Live change:** this moves live `lcvp-2017-cl-a5` from Audio Visual to Career Investigation + Audio Visual.

**18. `lcvp-2017-cl-c4a` (name, 1)**: paper p23, scheme p12 [10].
- **Printed:** "Name the business/enterprise you visited ...".
- **My reading:** Local Business Enterprises. **Earlier:** both readers the same. **Live:** the same (xa). The Atlas
  lists 2017 C4 under Local Business Enterprises.
- **Decision:** Local Business Enterprises, `r2`.

**19. `lcvp-2017-cl-c4a-2` (objectives, 2)**: the same pages.
- **Printed:** "... briefly outline two objectives your class has for the proposed visit." (2@1m). The answers: work
  as a team; knowledge of the business, working world, a job or health and safety; career opportunities; interview
  the business person; a portfolio item; improvement of skills.
- **My reading:** Local Business Enterprises. **Earlier:** reader 1 Enterprise Skills; reader 2 Local Business
  Enterprises.
- **Decision:** Local Business Enterprises, `r3` (agrees with reader 2).
- **Reason:** These are objectives for a visit-out to a business. The 19 November rule files planning or evaluating a
  visit-out under Local Business Enterprises, as live C4(b) and C4(c) are filed. Enterprise Skills fails: only two of
  the six answers (teamwork, skills) concern skills.

**20. `lcvp-2018-cl-c1d` (planning, 3)**: paper `exampapers/2018/LC462CLP000EV.pdf` p18, scheme p11 [9].
- **Printed:** "Planning, good managerial skills and product development are among the essential factors to ensuring
  continued success for any enterprise. Outline the importance of each." The planning answers: cash flow and
  budgeting, goals, SWOT, time frames, resources, roles, monitoring, information for investors.
- **My reading:** Local Business Enterprises. **Earlier:** both readers the same. **Live:** Enterprise Skills (xa,
  never read).
- **Decision:** Local Business Enterprises, `r2`.
- **Reason:** These are business planning answers for "any enterprise".
- **Live change:** this moves live `lcvp-2018-cl-c1d` from Enterprise Skills to Local Business Enterprises.

**21. `lcvp-2018-cl-c1d-2` (good managerial skills, 3)**: the same pages.
- **Printed answers:** financial management (budgets, capital investment, bank borrowing); runs effectively; managing
  employees, recruiting, HR; industrial relations, absenteeism, staff turnover; communicating with stakeholders;
  planning for recession or tax; leading/delegating; motivating staff.
- **My reading:** Local Business Enterprises. **Earlier:** reader 1 Local Business Enterprises; reader 2 Enterprise
  Skills.
- **Decision:** Local Business Enterprises, `r3` (agrees with reader 1).
- **Reason:** Most answers are about running a business (finance, staffing, industrial relations, economic planning).
  The 19 November third reader filed the same kind of ask (2013 C4(c), how an owner or manager makes sure targets are
  met) under Local Business Enterprises. Enterprise Skills is defensible on "leading" and "motivating": live 2024
  B3(ii), Sandra's management ability, is Enterprise Skills + Case Study. Settled with a note.

**22. `lcvp-2018-cl-c1d-3` (product development, 3)**: the same pages.
- **Printed answers:** the right product, market research to stay ahead, reputation, sales and profit.
- **My reading:** Local Business Enterprises. **Earlier:** both readers the same.
- **Decision:** Local Business Enterprises, `r2`.

**23–24. `lcvp-2021-cl-a6i` (skill, 2) and `lcvp-2021-cl-a6i-2` (quality, 2)**: paper `exampapers/2021/LC462CLP000EV.pdf` p6, scheme p5.
- **Printed:** "Name and explain one skill and one quality that Mark shows in his interview." ((1 + 1) + (1 + 1);
  "EXAMPLES OF SKILLS", "EXAMPLES OF QUALITIES").
- **My reading:** Job Seeking Skills + Audio Visual for both. **Earlier:** reader 1 Job Seeking Skills; reader 2 Audio
  Visual. **Live parent:** Job Seeking Skills + Audio Visual (r2).
- **Decision:** Job Seeking Skills + Audio Visual, `r3` for both (both readers' headings together).
- **Reason:** Splitting the card does not change what each part asks. Each part names an applicant's skill or quality
  (job-seeking content) and explains how Mark shows it in the recorded interview, so each part keeps the live card's
  two-reader filing.

**25. `lcvp-2025-cl-b3ii` (suggestion, 1)**: paper `exampapers/2025/LC462CLP000EV.pdf` p9 (case) and p12, scheme p8 [7].
- **Printed:** "Locals put forward suggestions to improve their town centre. Identify one specific suggestion that may
  have been put forward by the locals ..." (Suggestion 1m). The answers: traffic congestion, age friendly town,
  festivals, active travel, town voucher scheme, public places, vacant properties, relocate the schools, "Etc."
- **My reading:** Local Voluntary/Community Enterprises. **Earlier:** reader 1 An Enterprise Activity; reader 2 Local
  Voluntary/Community Enterprises. **Live:** Local Voluntary/Community Enterprises (r2).
- **Decision:** Local Voluntary/Community Enterprises, `r3` (agrees with reader 2).
- **Reason:** A community's idea for improving its town is community development, as B3(i) and B3(iii) are filed. The
  plan is the separate second ask. An Enterprise Activity fails because this part asks for the improvement, not the
  planning. It is not Case Study either: "may have been put forward" invites the student's own suggestion, and most of
  the answers are not in the case.

**26. `lcvp-2025-cl-b3ii-2` (action plan, 5)**: the same pages.
- **Printed:** "... and develop an action plan for your suggestion." (5 @ 1m, "NO MARKS FOR HEADINGS"). The answers:
  aims/objectives, research methods, analysis, resources/action steps, schedule, costings, evaluation methods.
- **My reading:** An Enterprise Activity. **Earlier:** both readers the same.
- **Decision:** An Enterprise Activity, `r2`.
- **Reason:** The marks are for the parts of an action plan, the planning document of the An Enterprise Activity unit,
  whatever the project.
- **Note:** live action-plan asks for community groups are filed under Local Voluntary/Community Enterprises; see the
  subject-wide notes.

**27–28. `lcvp-2025-cl-c6c` (advantages, 4) and `lcvp-2025-cl-c6c-2` (disadvantages, 4)**: paper p32, scheme p17 [16].
- **Printed:** "Discuss two advantages and two disadvantages of using technology by an employee who is working from
  home." (4 @2 (1+1)).
  - Advantages: work-life balance, communication, collaboration, fewer sick days, saving money.
  - Disadvantages: internet, equipment, cybersecurity, always available or burnout, distractions, health, isolation,
    cost.
- **My reading:** Introduction to Working Life for both.
- **Earlier:**
  - older reading (19 November R7 packet, `REVIEW/2026-11-19-lcvp-r7-2025-2026/reader-comparison.json`): root reader
    Enterprise Skills, second reader Introduction to Working Life;
  - later readings (2025 census root and second readers, `REVIEW/2026-11-19-lcvp-2025-full-source-census/agreed-filings.json`):
    Introduction to Working Life for both parts.
- **Live:** Local Business Enterprises (xa, never read).
- **Decision:** Introduction to Working Life, `r3` for both. This agrees with both later readers and the older second
  reader.
- **Reason:** The answers are an employee's working conditions at home, which is world-of-work content, as live 2023
  B2(ii) (remote working for an employee, Introduction to Working Life) is filed. Enterprise Skills fails: no answer
  is an enterprise skill, and the ICT parts of Q6 are (a) and (b).
- **Live change:** this moves live `lcvp-2025-cl-c6c` from Local Business Enterprises to Introduction to Working Life.

### Three ruling boundaries: 8 asks (`three-ruling-boundaries/proposal.json`). Read blind.
"Reader 1" is `earlierFirstReaderRows`; "reader 2" is `earlierSecondReaderRows`.

**29–32. `lcvp-2023-cl-c4c`, `-2`, `-3`, `-4` (Product/service, Price, Promotion, Place; 2 each)**: paper `exampapers/2023/LC462CLP000EV.pdf` p26, scheme pp15–16 [14–15].
- **Printed:** "Apply the marketing mix (Product, Price, Promotion, Place) to a business enterprise that you are
  familiar with." ("4 x 2 marks (1+1)", "No marks for headings").
- **My reading:** Local Business Enterprises for each. **Earlier:** reader 1 Local Business Enterprises (whole);
  reader 2 Local Business Enterprises for each P. **Live:** the same (xa). The Atlas lists 2023 C4 under Local
  Business Enterprises.
- **Decision:** Local Business Enterprises, `r2` for each.
- **Reason:** It asks for the marketing of a business the student knows. The four Ps share the one business the
  student chooses. That is a scoring link, not a filing difference.

**33–34. `lcvp-2023-cl-c5d` (statements, 3) and `lcvp-2023-cl-c5d-2` (expansions, 6)**: paper p30, scheme p18 [17].
- **Printed:** "Many employers are having problems recruiting employees. What can an employer do to attract potential
  employees to their organisation? Explain your answers." ("3 x 3 marks (1+1+1)", "Statement & 2 expansions", 15
  answers).
- **My reading:** Introduction to Working Life for both. **Earlier:** reader 1 Introduction to Working Life (whole);
  reader 2 Job Seeking Skills for both. **Live:** Job Seeking Skills (xa). The Atlas lists 2023 C5 under Introduction
  to Working Life.
- **Decision:** Introduction to Working Life, `r3` for both (agrees with reader 1).
- **Reason:** Twelve of the fifteen answers are terms and conditions of work: pay, rewards, conditions, hours,
  holidays, training, promotion, travel, wellbeing, working from home, a diverse workforce. The question's lead-in
  ("The workplace and its environment ...") and its C5(c) (contract of employment, Introduction to Working Life on
  main) are about the same. Job Seeking Skills fails: only three answers (advertise, recruit from abroad, head hunt)
  are recruitment, and none is about the job seeker.
- **Live change:** this moves live `lcvp-2023-cl-c5d` from Job Seeking Skills to Introduction to Working Life.

**35–36. `lcvp-2025-cl-c2b` (characteristics, 3) and `lcvp-2025-cl-c2b-2` (importance, 3)**: paper p19, scheme p10 [9].
- **Printed:** "List three characteristics that employers look for in potential employees. Explain why you think each
  is important." ("3@2m (1+1)"; hard worker, honest, communicator, adaptability, reliable, initiative, problem
  solving, team player).
- **My reading:** Job Seeking Skills for both. **Earlier:** reader 1 Introduction to Working Life for both; reader 2
  Job Seeking Skills (whole). **Live:** Job Seeking Skills (xa).
- **Decision:** Job Seeking Skills, `r3` for both (agrees with reader 2).
- **Reason:** What employers look for in applicants is job-seeking content. Live filings put the same ask there:
  - 2022 B2(iii), a person specification (r2);
  - 2017 C5(d), 2019 C1(b) and 2024 C4(a).

  Introduction to Working Life fails: the ask is about candidates before they are hired.
- **The "working-life versus job-seeking" difference** between this ask and C5(d) is deliberate. C5(d) asks what an
  employer offers (conditions of work). C2(b) asks what an employer looks for in a candidate.

### 2023 deferred C4(b): 3 asks (`2023-deferred-corrected-inputs/filing-preparation.json`). Read blind.
**37–39. `lcvp-2023-cl-deferred-c4b` (Services provided), `-c4b-2` (Finance), `-c4b-3` (Staffing), 2 each**: paper `deferredexams/2023/LC462CLP000EV.pdf` p25, scheme `deferredmarkingschemes/2023/LC462CLP000EV.pdf` p15 [14].
- **Printed:** "Consider a voluntary organisation that you are familiar with, and write an account of the above body
  under the following three headings. Services provided Finance Staffing" ("3 x 2m (0/2)", "No marks for headings").
- **My reading:** Local Voluntary/Community Enterprises for each. **Earlier:** two readers agreed Local
  Voluntary/Community Enterprises for the whole C4(b) (r2).
- **Evidence:** card topic `lcvp-link-modules-1-2`, and the Atlas lists the deferred 2023 C4 under Local
  Voluntary/Community Enterprises.
- **Decision:** Local Voluntary/Community Enterprises, `r2` for each.
- **Method:** the two earlier readers read the whole printed ask, which contains each part. This reading confirms each
  part on its own (R9). The card topic and the Atlas listing agree on the same single heading.

---

## Item 4: four literal row-label repairs
I compared `approved-inputs/original-builder-diagnosis/proposed-source-labels-4-cards.json` field by field with:
- the approved packet, `approved-inputs/effective-approved-cards.json`;
- today's live deck (`scripts/markbank/authored/lcvp.json` on origin/main).

Against the approved packet, the four cards change row `verbatim` labels only (3 + 3 + 1 + 1 = 8 fields). Every id,
conceptId, topicId, question, mark, permitted score, part and note is identical. The two live cards also differ from
today's live versions in total marks and question text, but those differences are already in the approved packet (the
approved splits); this repair adds none.

| Card | Approved label → proposed | What the scheme prints | Verdict |
|---|---|---|---|
| `lcvp-2023-cl-c4d` (live) | "Method + Explanation of Method" → "Method" (3 rows) | Scheme 2023 p16 [15], on separate lines: "1 for Method" / "1 for Explanation of Method" / "1 for reason of choosing Method". "Method" is printed exactly. The approved label joins two lines with a "+" the scheme does not print. The two parts keep "Method" and "Explanation of Method", both exact. | Approve |
| `lcvp-2024-cl-c3d-2` (new) | "First way to overcome + Second way to overcome" → "2 ways to overcome" (3 rows) | Scheme 2024 p10 [9], one bold line (rendered and checked): "Challenge/Issue 1m + 2 ways to overcome 1m, 1m". Exact: the digit 2, lower case. | Approve |
| `lcvp-2022-cl-c7c-2` (new) | "Four matching reasons" → "Four valid points" | Scheme 2022 p20, under (c): "Four valid points", then "4 x 2 marks (1m (way) + 1m (why))". Exact. | Approve |
| `lcvp-2018-cl-c2d` (live) | "Describe how your work experience/shadowing has influenced you in your choice of career." → "Describe how the work experience/shadowing has influenced you in your choice of career." | Scheme 2018 p13 [11]: "(d) Describe how the work experience/shadowing has influenced you in your choice of career." followed by "Refer to two possible career paths  evaluating each." Exact first sentence; the only change is "your" → "the". The paper (p21) prints "your", and the card's question keeps "your". Today's live row already reads "the". | Approve |

**Not part of this repair:** the component labels the repair leaves unchanged are not printed scheme text:
- "First way to overcome" / "Second way to overcome";
- "Reason 1" to "Reason 4";
- "Response 1" / "Response 2".

They are the approved packet's own control names. If the literal-label check is ever extended to components, they
will need the same treatment.

## Item 7: the 2016 B2(a) notice (a recommendation for the coordinator, not a decision)

**What is printed**
- **Paper:** `exampapers/2016/LC462CLPO00EV.pdf` p10: "(ii) Give two benefits to this stakeholder of becoming
  involved with the committee." There is no instruction to explain.
- **Scheme, B2(a)(ii):** `markingschemes/2016/LC462CLP000EV.pdf` p6 [4] prints "(If not linked; mark both and disallow
  the lower mark)", nine numbered answers, and "2 @ 2m (1 + 1)".
  - Answer 3 reads, in full: "Corporate Social Responsibility aspect".
  - Answers 1 "Business improvement", 4 "More informed on local issues", 7 "May help them develop new skills" and 8
    "Social aspect" are printed just as bare.
  - Answers 2, 6 and 9 carry a short development.
- **Elsewhere in the scheme:** the only other place CSR appears is p7 [5], Q2(b) answer 4, "Corporate Social
  Responsibility aspect.", again bare. The 2016 English paper never mentions CSR. No explanation of the CSR benefit
  is printed anywhere in the scheme.

**Recommendation: do not add the notice. Integrate the original 19 November payload** (`original-2016-proposed-cards.json`), which has no notice.
1. The scheme prints an answer for this part: nine benefits for the two asked, among them "Corporate Social
   Responsibility aspect" (scheme p6, printed page 4).
2. The paper asks for benefits, not explanations, so no separately asked explanation is missing.
3. CARD-STANDARD section 3 uses the fixed line only where the scheme prints no answer, or as the last row where it
   prints fewer answers than it gives marks for. Here it prints nine answers for two.
4. Flagging CSR while four other answers are equally bare would be inconsistent. Flagging all five would describe a
   gap the paper does not create.

The first reader's note ("CSR aspect is named but its personal benefit is not explained") describes the print
accurately, but it is not an R4 omission. Leaving the notice out also keeps this card clear of the open fault where
a 0-mark notice still shows a checkbox (STATUS item 2).

---

## Subject-wide points for the coordinator (outside these 39 asks; nothing changed)
1. **My Own Place asks on main are filed Work Placement by default (xa), and none of them tests work placement.**
   They are 11 live asks: `lcvp-2021-cl-c3a` to `c3d`, `lcvp-2022-cl-c5c`, `lcvp-2024-cl-c3a` to `c3d`,
   `lcvp-2025-cl-c1c` and `lcvp-2025-cl-c1d`.
   - For 2025 C1(c),(d) the Atlas itself lists Enterprise Skills, so the default contradicts the listing it was
     supposed to be narrowed by.
   - Codex's Work Placement fallback for 2013 C3 is the same fault.
   - These should be re-read with a second reading, as the 19 November ruling 3 did for Sections A and B.
2. **Action plans sit under two headings.** `lcvp-2025-cl-b3ii-2` is An Enterprise Activity (two new readers, confirmed
   here). The live community-group asks about action plans are Local Voluntary/Community Enterprises (r2):
   - 2026 B3(iii), "Construct an action plan for Slí Abhaile";
   - 2025 B3(i) and B3(iii).

   One heading should be chosen for action-plan asks. On R9 I read An Enterprise Activity, the Action Plan's unit;
   the 19 November "filed with its activity" rule points the other way for community projects.
3. **Live headings that move under these decisions.** Ids, conceptIds, marks and rows do not change. The 19 November
   coordinator ruling 1 says re-filing live cards part by part needs no separate approval.
   - `lcvp-2017-cl-a5`: Audio Visual → Career Investigation + Audio Visual
   - `lcvp-2018-cl-c1d`: Enterprise Skills → Local Business Enterprises
   - `lcvp-2023-cl-c5d`: Job Seeking Skills → Introduction to Working Life
   - `lcvp-2025-cl-c6c`: Local Business Enterprises → Introduction to Working Life

   Every other existing id keeps its live heading. That includes `lcvp-2021-cl-a6i`, which keeps Job Seeking Skills +
   Audio Visual.
4. **Evidence notes.**
   - `eleven-source-cases.json` states that its preparer had seen the earlier proposals, and it claims no reading of
     its own.
   - The five 2013 "first readings" in `first-topic-proposals.json` are informed copies of the parent reading, so I
     counted the parent reading once.
   - I found no figure in the evidence that disagreed with the pages I read.

## Table

| Case | Decision (heading ids; method) | Confidence |
|---|---|---|
| `lcvp-2010-cl-a5` | job-seeking-skills + audio-visual; r3 | settled with a note (two headings, neither reader's alone) |
| `lcvp-2012-cl-a3` | enterprise-skills; r3 | settled with a note (my first reading was Audio Visual) |
| `lcvp-2012-cl-a6` | enterprise-skills; r3 | settled with a note (my first reading was Audio Visual) |
| `lcvp-2013-cl-a3` | audio-visual; r3 | settled |
| `lcvp-2013-cl-c3a` | local-voluntarycommunity-enterprises; r2 | settled |
| `lcvp-2013-cl-c3b` | enterprise-skills; r2 | settled with a note (subject-wide survey heading) |
| `lcvp-2013-cl-c3c` | local-voluntarycommunity-enterprises; r2 | settled |
| `lcvp-2013-cl-c3c-2` | local-voluntarycommunity-enterprises; r2 | settled |
| `lcvp-2013-cl-c6c` | enterprise-skills; r2 | settled |
| `lcvp-2023-cl-deferred-a4` | introduction-to-working-life + audio-visual; r3 | settled with a note (two headings) |
| `lcvp-2023-cl-deferred-a6` | work-placement + audio-visual; r3 | settled (same as live June twin) |
| `lcvp-2015-cl-c1a` | an-enterprise-activity; r3 | settled (read after seeing earlier headings) |
| `lcvp-2015-cl-c1a-2` | an-enterprise-activity; r3 | settled (read after seeing earlier headings) |
| `lcvp-2016-cl-b2a` | local-voluntarycommunity-enterprises; r2 | settled |
| `lcvp-2016-cl-b2aii` | local-voluntarycommunity-enterprises; r2 | settled |
| `lcvp-2017-cl-a5` | career-investigation + audio-visual; r3 | settled with a note (live heading moves; not blind) |
| `lcvp-2017-cl-a5-2` | career-investigation + audio-visual; r3 | settled with a note (not blind) |
| `lcvp-2017-cl-c4a` | local-business-enterprises; r2 | settled |
| `lcvp-2017-cl-c4a-2` | local-business-enterprises; r3 | settled (not blind) |
| `lcvp-2018-cl-c1d` | local-business-enterprises; r2 | settled (live heading moves) |
| `lcvp-2018-cl-c1d-2` | local-business-enterprises; r3 | settled with a note (Enterprise Skills defensible; not blind) |
| `lcvp-2018-cl-c1d-3` | local-business-enterprises; r2 | settled |
| `lcvp-2021-cl-a6i` | job-seeking-skills + audio-visual; r3 | settled (= live parent; not blind) |
| `lcvp-2021-cl-a6i-2` | job-seeking-skills + audio-visual; r3 | settled (not blind) |
| `lcvp-2025-cl-b3ii` | local-voluntarycommunity-enterprises; r3 | settled (not blind) |
| `lcvp-2025-cl-b3ii-2` | an-enterprise-activity; r2 | settled with a note (subject-wide action-plan heading) |
| `lcvp-2025-cl-c6c` | introduction-to-working-life; r3 | settled (live heading moves) |
| `lcvp-2025-cl-c6c-2` | introduction-to-working-life; r3 | settled |
| `lcvp-2023-cl-c4c`, `-2`, `-3`, `-4` | local-business-enterprises; r2 each | settled |
| `lcvp-2023-cl-c5d` | introduction-to-working-life; r3 | settled (live heading moves) |
| `lcvp-2023-cl-c5d-2` | introduction-to-working-life; r3 | settled |
| `lcvp-2025-cl-c2b` | job-seeking-skills; r3 | settled |
| `lcvp-2025-cl-c2b-2` | job-seeking-skills; r3 | settled |
| `lcvp-2023-cl-deferred-c4b`, `-c4b-2`, `-c4b-3` | local-voluntarycommunity-enterprises; r2 each | settled |
| Label `lcvp-2023-cl-c4d` | approve "Method" | settled |
| Label `lcvp-2024-cl-c3d-2` | approve "2 ways to overcome" | settled |
| Label `lcvp-2022-cl-c7c-2` | approve "Four valid points" | settled |
| Label `lcvp-2018-cl-c2d` | approve "the" for "your" | settled |
| 2016 B2(a)(ii) notice | recommend: do not add (scheme p6 [4] prints the answer; paper asks no explanation) | recommendation; coordinator rules |

All heading ids above take the prefix `link-modules-common-` with the unit number as in the key at the top (for
example `link-modules-common-1-job-seeking-skills`, `link-modules-common-audio-visual`).
