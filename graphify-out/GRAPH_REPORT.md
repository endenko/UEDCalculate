# Graph Report - NewprojectaboutApp  (2026-12-26)

## Corpus Check
- 129 files · ~129,828 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 13 file(s) not represented in the graph (top: (none) 7, .csv 2, .example 1)

## Summary
- 1125 nodes · 3080 edges · 41 communities (37 shown, 4 thin omitted)
- Extraction: 98% EXTRACTED · 2% INFERRED · 0% AMBIGUOUS · INFERRED: 55 edges (avg confidence: 0.85)
- Token cost: 0 input · 0 output

## Community Hubs (Navigation)
- Community 0
- Community 1
- Community 2
- Community 3
- Community 4
- Community 5
- Community 6
- Community 7
- Community 8
- Community 9
- Community 10
- Community 11
- Community 12
- Community 13
- Community 14
- Community 15
- Community 16
- Community 17
- Community 18
- Community 19
- Community 20
- Community 21
- Community 22
- Community 23
- Community 24
- Community 25
- Community 26
- Community 27
- Community 28
- Community 29
- Community 30
- Community 31
- Community 32
- Community 33
- Community 34
- Community 35
- Community 36
- Community 37
- Community 39
- Community 40

## God Nodes (most connected - your core abstractions)
1. `esc()` - 45 edges
2. `putItem()` - 44 edges
3. `icon()` - 43 edges
4. `getAll()` - 41 edges
5. `renderIcons()` - 38 edges
6. `toast()` - 38 edges
7. `summarize()` - 35 edges
8. `normalize()` - 30 edges
9. `openModal()` - 28 edges
10. `renderGrades()` - 28 edges

## Surprising Connections (you probably didn't know these)
- `health()` --calls--> `engine_status()`  [EXTRACTED]
  app.py → ocr/engines.py
- `_run_ocr_file()` --calls--> `computer_words()`  [EXTRACTED]
  app.py → ocr/engines.py
- `_run_ocr_file()` --calls--> `handwriting_words()`  [EXTRACTED]
  app.py → ocr/engines.py
- `_run_ocr_file()` --calls--> `_tesseract_is_available()`  [EXTRACTED]
  app.py → ocr/engines.py
- `_run_ocr_file()` --uses--> `PhotoPrepareError`  [INFERRED]
  app.py → ocr/prepare.py

## Import Cycles
- None detected.

## Communities (41 total, 4 thin omitted)

### Community 0 - "Community 0"
Cohesion: 0.08
Nodes (127): RFC-5545, buildIcsText(), downloadBlob(), exportGradesExcel(), exportIcsCalendar(), exportJsonBackup(), googleCalendarLink(), icsEscape() (+119 more)

### Community 1 - "Community 1"
Cohesion: 0.05
Nodes (58): _code(), _hoc_ky_header(), parse_plan(), _semester_number(), auto_correct_universal(), get_db_connection(), home(), no_accent_vietnamese() (+50 more)

### Community 2 - "Community 2"
Cohesion: 0.06
Nodes (28): computer_words(), engine_status(), _get_hybrid(), _get_paddle_ocr(), _get_rapid(), _google_is_available(), google_words(), handwriting_words() (+20 more)

### Community 3 - "Community 3"
Cohesion: 0.06
Nodes (29): _assign(), _best_under_cap(), _ck_for(), component_score(), cpa(), cpa_outlook(), consider(), walk() (+21 more)

### Community 4 - "Community 4"
Cohesion: 0.08
Nodes (33): _run_ocr_file(), term_label(), _contrast(), _crop_content(), _deskew(), _downscale(), _fit_side(), _is_heic() (+25 more)

### Community 5 - "Community 5"
Cohesion: 0.07
Nodes (37): academic_grades_calculate(), academic_grades_simulate(), academic_roadmap(), academic_semesters(), api_calendar_ics_export(), api_timetable_conflicts(), _attach_cid(), _bucket() (+29 more)

### Community 6 - "Community 6"
Cohesion: 0.10
Nodes (28): _attempt_sort(), _bands(), _classify_drl(), component_result(), _course_key(), _d(), _downgrade(), drl_result() (+20 more)

### Community 7 - "Community 7"
Cohesion: 0.06
Nodes (11): build_xlsx(), _cell(), _col(), grade_sheets(), _sheet_name(), _sheet_xml(), ApiV2Tests, EnhancedScheduleOcrTests (+3 more)

### Community 8 - "Community 8"
Cohesion: 0.08
Nodes (7): _load_recent(), _mean(), OcrQueue, _save_recent(), _trim_memory(), QueueTests, runner()

### Community 9 - "Community 9"
Cohesion: 0.15
Nodes (41): addPicked(), badge(), bestReachable(), bind(), blank(), closeEditor(), collectKeys(), cpa() (+33 more)

### Community 10 - "Community 10"
Cohesion: 0.13
Nodes (33): addClass(), addExam(), addProfile(), applyProfile(), applyTheme(), courseLine(), deleteProfile(), emptySchedule() (+25 more)

### Community 11 - "Community 11"
Cohesion: 0.11
Nodes (24): api_academics(), api_advise(), api_components(), api_drl(), api_export_xlsx(), api_faculties(), api_gpa_series(), api_lookup() (+16 more)

### Community 12 - "Community 12"
Cohesion: 0.09
Nodes (29): dependencies, @capacitor/camera@^6.0.2, @capacitor/core@^6.1.0, @capacitor/local-notifications@^6.0.2, @capacitor/splash-screen@^6.0.2, @capacitor/status-bar@^6.0.1, description, devDependencies (+21 more)

### Community 13 - "Community 13"
Cohesion: 0.11
Nodes (23): addManualSubject(), beginScanFile(), calculateStats(), canDecodeImage(), clearAllData(), confirmOCR(), downscale(), escapeHtml() (+15 more)

### Community 14 - "Community 14"
Cohesion: 0.11
Nodes (15): academic_courses(), all_subjects(), _build_course_index(), by_code(), clean_course_name(), clear_lookup_cache(), course_index(), _ensure_db_dir() (+7 more)

### Community 15 - "Community 15"
Cohesion: 0.14
Nodes (13): _cpa(), _credits(), _credits_at_four(), _groups(), retake_suggestions(), scholarship_report(), _tier_for(), warning_report() (+5 more)

### Community 16 - "Community 16"
Cohesion: 0.14
Nodes (11): build_board(), categorize(), _clean(), extract_dates(), _fetch_wp(), _fold(), get_board(), _read_cache() (+3 more)

### Community 17 - "Community 17"
Cohesion: 0.19
Nodes (19): addDeadline(), b64url(), b64urlDecode(), checkReminders(), decodeShare(), enableReminders(), encodeShare(), esc() (+11 more)

### Community 18 - "Community 18"
Cohesion: 0.18
Nodes (14): auth_url(), build_ics(), _clock(), ensure_ued_calendar(), exchange_code(), _ics_escape(), iter_events(), _json_request() (+6 more)

### Community 19 - "Community 19"
Cohesion: 0.35
Nodes (16): bindOnce(), clamp(), close(), exportJpeg(), fitScale(), onDown(), onMove(), onUp() (+8 more)

### Community 20 - "Community 20"
Cohesion: 0.26
Nodes (10): api_ocr_cpa(), api_ocr_examination(), api_ocr_grade_summary(), api_ocr_timetable(), api_ocr_transcript(), _dispatch_sync_ocr(), health(), ocr_job_submit() (+2 more)

### Community 21 - "Community 21"
Cohesion: 0.31
Nodes (12): docker_ready(), ensure_swap(), fetch_app(), install_docker(), install_python_packages(), os_id(), python_bin(), user-data.sh script (+4 more)

### Community 22 - "Community 22"
Cohesion: 0.24
Nodes (4): make(), CalcParityTests, _run_js_calc(), _to_py_courses()

### Community 23 - "Community 23"
Cohesion: 0.47
Nodes (11): browser(), crops(), font(), main(), save(), step_computer(), step_login(), step_menu() (+3 more)

### Community 25 - "Community 25"
Cohesion: 0.17
Nodes (7): api_match(), auto_correct_universal(), expand_abbr(), _grades_from_tail(), parse_handwriting(), quy_doi_chuan(), _split_handwriting_line()

### Community 26 - "Community 26"
Cohesion: 0.27
Nodes (7): _clean_raw_name(), extract_term(), _fold_line(), parse_computer(), _row_from_parts(), _skip_ocr_line(), ParseTests

### Community 27 - "Community 27"
Cohesion: 0.17
Nodes (11): key, value, services, buildCommand, envVars, healthCheckPath, name, plan (+3 more)

### Community 28 - "Community 28"
Cohesion: 0.38
Nodes (10): escape(), fmt(), loadNews(), partEditor(), payload(), refreshAcademics(), renderNews(), renderSummary() (+2 more)

### Community 29 - "Community 29"
Cohesion: 0.31
Nodes (4): clean_name(), main(), parse_page(), strip()

### Community 30 - "Community 30"
Cohesion: 0.20
Nodes (9): build, container_name, environment, image, ports, restart, volumes, services (+1 more)

### Community 31 - "Community 31"
Cohesion: 0.36
Nodes (5): _catalog(), main(), _ocr_pdf(), _urls(), _words()

### Community 32 - "Community 32"
Cohesion: 0.22
Nodes (6): google_calendar_callback(), google_calendar_start(), google_calendar_status(), google_calendar_sync(), oauth_enabled(), CalendarFeedTests

### Community 33 - "Community 33"
Cohesion: 0.22
Nodes (5): _phone_row_cut(), reconstruct_lines(), reconstruct_lines_anchor(), reconstruct_lines_phone(), _x_separated()

### Community 34 - "Community 34"
Cohesion: 0.43
Nodes (7): ensure_tables(), google_session(), load_feed(), revoke_feed(), save_feed(), save_google(), get_db()

### Community 35 - "Community 35"
Cohesion: 0.36
Nodes (4): esc(), paintReview(), poll(), scan()

### Community 36 - "Community 36"
Cohesion: 0.29
Nodes (6): excludeFiles, maxDuration, memory, framework, functions, app.py

### Community 37 - "Community 37"
Cohesion: 0.40
Nodes (3): firedKeys, PRECACHE, reminderItems

## Knowledge Gaps
- **1 isolated node(s):** `RFC-5545`
  These have ≤1 connection - possible missing edges. (Counts symbols only; 230 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **4 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `normalize()` connect `Community 1` to `Community 5`, `Community 8`, `Community 11`, `Community 14`, `Community 25`, `Community 29`?**
  _High betweenness centrality (0.023) - this node is a cross-community bridge._
- **What connects `RFC-5545` to the rest of the system?**
  _1 weakly-connected nodes found - possible missing edges._
- **Should `Community 0` be split into smaller, more focused modules?**
  _Cohesion score 0.08151340996168582 - nodes in this community are weakly interconnected._
- **Why does `_run_ocr_file()` connect `Community 4` to `Community 33`, `Community 2`, `Community 1`, `Community 11`, `Community 20`, `Community 25`, `Community 26`?**
  _High betweenness centrality (0.017) - this node is a cross-community bridge._
- **Should `Community 1` be split into smaller, more focused modules?**
  _Cohesion score 0.05002337540906966 - nodes in this community are weakly interconnected._
- **Should `Community 2` be split into smaller, more focused modules?**
  _Cohesion score 0.05750658472344162 - nodes in this community are weakly interconnected._
- **Should `Community 3` be split into smaller, more focused modules?**
  _Cohesion score 0.06448087431693988 - nodes in this community are weakly interconnected._