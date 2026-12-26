# Graph Report - NewprojectaboutApp  (2026-12-26)

## Corpus Check
- 156 files · ~185,496 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 16 file(s) not represented in the graph (top: (none) 7, .onnx 3, .csv 2)

## Summary
- 1967 nodes · 5205 edges · 84 communities (59 shown, 25 thin omitted)
- Extraction: 98% EXTRACTED · 2% INFERRED · 0% AMBIGUOUS · INFERRED: 130 edges (avg confidence: 0.85)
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
- Community 38
- Community 39
- Community 40
- Community 41
- Community 42
- Community 43
- Community 44
- Community 45
- Community 46
- Community 47
- Community 48
- Community 49
- Community 50
- Community 51
- Community 52
- Community 53
- Community 54
- Community 55
- Community 56
- Community 57
- Community 58
- Community 59
- Community 60
- Community 61
- Community 62
- Community 63
- Community 65
- Community 66
- Community 68
- Community 69
- Community 70
- Community 71
- Community 72
- Community 73
- Community 74
- Community 75
- Community 76
- Community 77
- Community 78
- Community 79
- Community 80
- Community 82

## God Nodes (most connected - your core abstractions)
1. `Js` - 72 edges
2. `An` - 63 edges
3. `Ns` - 58 edges
4. `esc()` - 53 edges
5. `putItem()` - 52 edges
6. `icon()` - 51 edges
7. `getAll()` - 48 edges
8. `toast()` - 47 edges
9. `renderIcons()` - 45 edges
10. `s()` - 43 edges

## Surprising Connections (you probably didn't know these)
- `_run_ocr_file()` --uses--> `PhotoPrepareError`  [INFERRED]
  app.py → ocr/prepare.py
- `health()` --calls--> `engine_status()`  [EXTRACTED]
  app.py → ocr/engines.py
- `_run_ocr_file()` --calls--> `computer_words()`  [EXTRACTED]
  app.py → ocr/engines.py
- `_run_ocr_file()` --calls--> `handwriting_words()`  [EXTRACTED]
  app.py → ocr/engines.py
- `_run_ocr_file()` --calls--> `looks_like_phone_capture()`  [EXTRACTED]
  app.py → ocr/prepare.py

## Import Cycles
- None detected.

## Communities (84 total, 25 thin omitted)

### Community 0 - "Community 0"
Cohesion: 0.06
Nodes (175): RFC-5545, buildIcsText(), downloadBlob(), exportGradesExcel(), exportIcsCalendar(), exportJsonBackup(), googleCalendarLink(), icsEscape() (+167 more)

### Community 1 - "Community 1"
Cohesion: 0.06
Nodes (8): Ae(), d(), Di(), getValueForPixel(), js(), Js, xo, Xs()

### Community 2 - "Community 2"
Cohesion: 0.04
Nodes (36): at(), beforeDatasetDraw(), beforeDatasetsDraw(), beforeDraw(), beforeLayout(), Bt(), ca(), da() (+28 more)

### Community 3 - "Community 3"
Cohesion: 0.06
Nodes (16): _a(), Ci(), Eo, f(), generateLabels(), gs(), Hs, initialize() (+8 more)

### Community 4 - "Community 4"
Cohesion: 0.07
Nodes (42): _contrast(), _crop_content(), _deskew(), _downscale(), _fit_side(), _is_heic(), looks_like_phone_capture(), _open_pil() (+34 more)

### Community 5 - "Community 5"
Cohesion: 0.06
Nodes (34): computer_words(), engine_status(), _get_hybrid(), _get_paddle_ocr(), _get_rapid(), _google_is_available(), google_words(), handwriting_words() (+26 more)

### Community 6 - "Community 6"
Cohesion: 0.07
Nodes (38): academic_courses(), academic_grades_calculate(), academic_grades_simulate(), academic_roadmap(), academic_semesters(), api_calendar_ics_export(), api_timetable_conflicts(), _attach_cid() (+30 more)

### Community 7 - "Community 7"
Cohesion: 0.07
Nodes (42): api_academics(), api_advise(), api_components(), api_drl(), api_faculties(), api_gpa_series(), api_lookup(), api_match() (+34 more)

### Community 8 - "Community 8"
Cohesion: 0.07
Nodes (13): ce(), de, he(), It(), kt(), mt(), Qs, qt() (+5 more)

### Community 9 - "Community 9"
Cohesion: 0.15
Nodes (41): addPicked(), badge(), bestReachable(), bind(), blank(), closeEditor(), collectKeys(), cpa() (+33 more)

### Community 10 - "Community 10"
Cohesion: 0.13
Nodes (33): addClass(), addExam(), addProfile(), applyProfile(), applyTheme(), courseLine(), deleteProfile(), emptySchedule() (+25 more)

### Community 11 - "Community 11"
Cohesion: 0.09
Nodes (9): buildLookupTable(), eo(), Fo(), _generate(), _getTimestampsForTable(), initOffsets(), no, nt() (+1 more)

### Community 12 - "Community 12"
Cohesion: 0.09
Nodes (16): auto_correct_universal(), expand_abbr(), all_subjects(), _build_course_index(), by_code(), clean_course_name(), clear_lookup_cache(), course_index() (+8 more)

### Community 13 - "Community 13"
Cohesion: 0.12
Nodes (6): _rss_kb(), _catalog(), main(), _ocr_pdf(), _urls(), _words()

### Community 14 - "Community 14"
Cohesion: 0.14
Nodes (22): calendar_ics(), auth_url(), build_ics(), _clock(), ensure_tables(), ensure_ued_calendar(), exchange_code(), google_session() (+14 more)

### Community 15 - "Community 15"
Cohesion: 0.09
Nodes (29): dependencies, @capacitor/camera@^6.0.2, @capacitor/core@^6.1.0, @capacitor/local-notifications@^6.0.2, @capacitor/splash-screen@^6.0.2, @capacitor/status-bar@^6.0.1, description, devDependencies (+21 more)

### Community 17 - "Community 17"
Cohesion: 0.10
Nodes (14): bo, Bo(), De(), et(), H(), ii(), label(), mo() (+6 more)

### Community 18 - "Community 18"
Cohesion: 0.13
Nodes (19): _run_ocr_file(), _attach_detection(), _build_schedule_payload(), _build_summary_payload(), _build_transcript_payload(), _engine_name(), term_label(), annotate_transcript_rows() (+11 more)

### Community 19 - "Community 19"
Cohesion: 0.11
Nodes (23): addManualSubject(), beginScanFile(), calculateStats(), canDecodeImage(), clearAllData(), confirmOCR(), downscale(), escapeHtml() (+15 more)

### Community 20 - "Community 20"
Cohesion: 0.09
Nodes (27): ai(), ao(), dataset(), draw(), Ee(), hi(), ho(), index() (+19 more)

### Community 21 - "Community 21"
Cohesion: 0.11
Nodes (26): b(), Do(), e(), ei(), fs(), g(), gi(), je() (+18 more)

### Community 22 - "Community 22"
Cohesion: 0.14
Nodes (16): _assign(), _best_under_cap(), _ck_for(), cpa(), _d(), _downgrade(), _gpa_value(), letter_of() (+8 more)

### Community 23 - "Community 23"
Cohesion: 0.14
Nodes (13): _cpa(), _credits(), _credits_at_four(), _groups(), retake_suggestions(), scholarship_report(), _tier_for(), warning_report() (+5 more)

### Community 24 - "Community 24"
Cohesion: 0.13
Nodes (13): _grades_from_tail(), parse_handwriting(), quy_doi_chuan(), _split_handwriting_line(), _code(), _hoc_ky_header(), parse_plan(), _semester_number() (+5 more)

### Community 25 - "Community 25"
Cohesion: 0.11
Nodes (10): a(), configure(), determineDataLimits(), _i(), j(), ko, r(), ri() (+2 more)

### Community 26 - "Community 26"
Cohesion: 0.11
Nodes (9): api_export_xlsx(), build_xlsx(), _cell(), _col(), grade_sheets(), _sheet_name(), _sheet_xml(), XlsxTests (+1 more)

### Community 27 - "Community 27"
Cohesion: 0.18
Nodes (21): _blob(), _code(), _day(), _detect_exam_type(), _explode(), _header_kind(), _iso_date(), _marks() (+13 more)

### Community 28 - "Community 28"
Cohesion: 0.21
Nodes (19): _attempt_sort(), _bands(), _course_key(), _d(), _downgrade(), hang_tot_nghiep(), hoc_luc(), _merge_summer_warnings() (+11 more)

### Community 30 - "Community 30"
Cohesion: 0.18
Nodes (4): _load_recent(), OcrQueue, QueueTests, runner()

### Community 31 - "Community 31"
Cohesion: 0.14
Nodes (11): build_board(), categorize(), _clean(), extract_dates(), _fetch_wp(), _fold(), get_board(), _read_cache() (+3 more)

### Community 32 - "Community 32"
Cohesion: 0.19
Nodes (19): addDeadline(), b64url(), b64urlDecode(), checkReminders(), decodeShare(), enableReminders(), encodeShare(), esc() (+11 more)

### Community 33 - "Community 33"
Cohesion: 0.18
Nodes (13): auto_correct_universal(), get_db_connection(), home(), no_accent_vietnamese(), parse_computer(), parse_handwriting(), perform_cloud_ocr_handwriting(), perform_local_ocr_computer() (+5 more)

### Community 34 - "Community 34"
Cohesion: 0.16
Nodes (3): Ie(), ke(), ze()

### Community 36 - "Community 36"
Cohesion: 0.13
Nodes (12): be(), ct(), _e(), ge(), ms(), pe(), ps(), _s() (+4 more)

### Community 37 - "Community 37"
Cohesion: 0.14
Nodes (17): aa(), afterDatasetsUpdate(), _calculateBarIndexPixels(), Fn(), _getRuler(), _getStackCount(), _getStackIndex(), _getStacks() (+9 more)

### Community 38 - "Community 38"
Cohesion: 0.19
Nodes (9): _classify_drl(), component_result(), drl_result(), letter_from_score10(), round1(), component_score(), ComponentTests, DrlTests (+1 more)

### Community 39 - "Community 39"
Cohesion: 0.15
Nodes (8): cpa_outlook(), consider(), walk(), _credits_afford(), _credits_until(), _label(), retake_downgrade_note(), OutlookTests

### Community 40 - "Community 40"
Cohesion: 0.35
Nodes (16): bindOnce(), clamp(), close(), exportJpeg(), fitScale(), onDown(), onMove(), onUp() (+8 more)

### Community 42 - "Community 42"
Cohesion: 0.13
Nodes (12): an(), cn(), dn(), hn(), Jn(), kn(), ln(), qn() (+4 more)

### Community 44 - "Community 44"
Cohesion: 0.20
Nodes (4): getLabelAndValue(), getMaxOverflow(), $n, resolveDataElementOptions()

### Community 47 - "Community 47"
Cohesion: 0.20
Nodes (3): Rs(), rt(), zs()

### Community 48 - "Community 48"
Cohesion: 0.31
Nodes (12): docker_ready(), ensure_swap(), fetch_app(), install_docker(), install_python_packages(), os_id(), python_bin(), user-data.sh script (+4 more)

### Community 49 - "Community 49"
Cohesion: 0.27
Nodes (7): _clean_raw_name(), extract_term(), _fold_line(), parse_computer(), _row_from_parts(), _skip_ocr_line(), ParseTests

### Community 50 - "Community 50"
Cohesion: 0.17
Nodes (11): key, value, services, buildCommand, envVars, healthCheckPath, name, plan (+3 more)

### Community 51 - "Community 51"
Cohesion: 0.24
Nodes (3): solve(), ComponentTests, SolveTests

### Community 52 - "Community 52"
Cohesion: 0.24
Nodes (4): dt(), u(), vn(), wn()

### Community 55 - "Community 55"
Cohesion: 0.38
Nodes (10): escape(), fmt(), loadNews(), partEditor(), payload(), refreshAcademics(), renderNews(), renderSummary() (+2 more)

### Community 56 - "Community 56"
Cohesion: 0.20
Nodes (10): addElements(), es(), is(), ns(), os(), pt(), Qi(), ss() (+2 more)

### Community 58 - "Community 58"
Cohesion: 0.31
Nodes (4): clean_name(), main(), parse_page(), strip()

### Community 59 - "Community 59"
Cohesion: 0.20
Nodes (9): build, container_name, environment, image, ports, restart, volumes, services (+1 more)

### Community 60 - "Community 60"
Cohesion: 0.24
Nodes (3): _mean(), _save_recent(), _trim_memory()

### Community 61 - "Community 61"
Cohesion: 0.22
Nodes (5): _phone_row_cut(), reconstruct_lines(), reconstruct_lines_anchor(), reconstruct_lines_phone(), _x_separated()

### Community 62 - "Community 62"
Cohesion: 0.33
Nodes (4): Bn(), _calculateBarValuePixels(), Ls(), updateElements()

### Community 63 - "Community 63"
Cohesion: 0.22
Nodes (7): buildTicks(), getPixelForTick(), getPixelForValue(), go(), init(), parse(), po()

### Community 68 - "Community 68"
Cohesion: 0.36
Nodes (4): esc(), paintReview(), poll(), scan()

### Community 70 - "Community 70"
Cohesion: 0.39
Nodes (3): CalcParityTests, _run_js_calc(), _to_py_courses()

### Community 73 - "Community 73"
Cohesion: 0.29
Nodes (6): excludeFiles, maxDuration, memory, framework, functions, app.py

### Community 74 - "Community 74"
Cohesion: 0.40
Nodes (3): firedKeys, PRECACHE, reminderItems

### Community 76 - "Community 76"
Cohesion: 0.40
Nodes (3): Bi(), Fi(), zi()

## Knowledge Gaps
- **1 isolated node(s):** `RFC-5545`
  These have ≤1 connection - possible missing edges. (Counts symbols only; 372 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **25 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.