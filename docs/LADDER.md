# سلم المستويات (Ladder)

الملف ده بيتولد من `room.json` بـ`python3 tools/gen_ladder.py` - مفيش رقم مكتوب بالإيد.
**الإجمالي: 110 لاب على 5 مستويات، 163,850 نقطة.**


## Easy - 18 لاب، 4,500 نقطة

- الأفكار: enumeration, default creds, exposed files, LFI
- الامتحان: `room18_final_exam` (400 نقطة)
- محور الامتحان: خطوات 6، غموض المدخل 3، مصادر 5

| # | اللاب | النقط | الفكرة |
|---|---|---|---|
| 1 | room1_web_enum | 100 | Web |
| 2 | room2_service_fingerprint | 118 | Network |
| 3 | room3_hidden_dir | 135 | Web |
| 4 | room4_weak_login | 153 | Identity |
| 5 | room5_info_leak | 171 | Web |
| 6 | room6_robots | 188 | Web |
| 7 | room7_cmd_inj | 206 | Web |
| 8 | room8_open_dir | 224 | Web |
| 9 | room9_api_manip | 241 | Web |
| 10 | room10_weak_ssh | 259 | Identity |
| 11 | room11_hint_leak | 276 | Web |
| 12 | room12_git_exposure | 294 | Web |
| 13 | room13_combo_exploit | 312 | Web |
| 14 | room14_backup_hunt | 329 | Recon |
| 15 | room15_header_leak | 347 | Web |
| 16 | room16_lfi_easy | 365 | Web |
| 17 | room17_adb_sim | 382 | Mobile |
| 18 | room18_final_exam | 400 | Web |

## Medium - 23 لاب، 13,800 نقطة

- الأفكار: JWT, SSRF, SQLi, upload, two-step chains
- الامتحان: `room36_medium_final` (800 نقطة)
- محور الامتحان: خطوات 6، غموض المدخل 3، مصادر 5

| # | اللاب | النقط | الفكرة |
|---|---|---|---|
| 1 | room19_multi_leak | 400 | Web |
| 2 | room20_js_hidden_admin | 418 | Web |
| 3 | room21_jwt_auth | 436 | Identity |
| 4 | room22_combo_attack | 455 | Web |
| 5 | room23_env_exposure | 473 | Web |
| 6 | room24_mass_assignment | 491 | Identity |
| 7 | room25_blind_enum | 509 | Web |
| 8 | room26_file_upload | 527 | Web |
| 9 | room27_internal_api | 545 | Identity |
| 10 | room28_password_reuse | 564 | Identity |
| 11 | room29_real_chain | 582 | Network |
| 12 | room30_chained_exploit | 600 | Network |
| 13 | room31_ssrf_internal | 618 | Web |
| 14 | ai01_prompt_injection | 636 | AI |
| 15 | room32_path_traversal | 655 | Web |
| 16 | ai02_rag_poison | 673 | AI |
| 17 | room33_race_login | 691 | Business-Logic |
| 18 | do01_log_forensics | 709 | Defense-Ops |
| 19 | room34_full_pentest | 727 | Network |
| 20 | cloud01_imds_role | 745 | Cloud |
| 21 | room35_insecure_apk | 764 | Mobile |
| 22 | crypto01_weak_rsa | 782 | Crypto |
| 23 | room36_medium_final | 800 | Web |

## Medium-Advanced - 22 لاب، 25,300 نقطة

- الأفكار: logic flaws, NoSQLi, pivoting, blind inference, races
- الامتحان: `room55_final_exam` (1,500 نقطة)
- محور الامتحان: خطوات 6، غموض المدخل 3، مصادر 5

| # | اللاب | النقط | الفكرة |
|---|---|---|---|
| 1 | room37_shadow_leak | 800 | Web |
| 2 | room38_frontend_attack | 833 | Web |
| 3 | room39_jwt_boundary_break | 867 | Identity |
| 4 | room40_api_expansion | 900 | Web |
| 5 | room41_cloud_misconfig | 933 | Cloud |
| 6 | room42_business_logic | 967 | Business-Logic |
| 7 | room43_blind_inference | 1,000 | Web |
| 8 | room44_file_upload_rce | 1,033 | Web |
| 9 | room45_dev_endpoints | 1,067 | Web |
| 10 | room46_cross_service_reuse | 1,100 | Identity |
| 11 | room47_true_pivot | 1,133 | Network |
| 12 | room48_full_pentest_chain | 1,167 | Crypto |
| 13 | room49_logic_exploitation | 1,200 | Identity |
| 14 | room50_ssrf_cloud_pivot | 1,233 | Cloud |
| 15 | room51_path_traversal_chain | 1,267 | Web |
| 16 | room52_race_idor_bypass | 1,300 | Business-Logic |
| 17 | room53_adb_api_bypass | 1,333 | Mobile |
| 18 | ai03_tool_abuse | 1,367 | AI |
| 19 | sc01_dependency_confusion | 1,400 | Supply-Chain |
| 20 | room54_capstone | 1,433 | Web |
| 21 | bin01_pyc_reverse | 1,467 | Binary |
| 22 | room55_final_exam | 1,500 | Web |

## Hard - 26 لاب، 52,000 نقطة

- الأفكار: deserialisation, oracle, kid injection, multi-service pivots
- الامتحان: `room80_capstone_final` (2,500 نقطة)
- محور الامتحان: خطوات 6، غموض المدخل 3، مصادر 5

| # | اللاب | النقط | الفكرة |
|---|---|---|---|
| 1 | room56_hard_partial_exposure | 1,500 | Binary |
| 2 | room57_auth_drift | 1,540 | Identity |
| 3 | room58_token_desync | 1,580 | Web |
| 4 | room59_ghost_endpoints | 1,620 | Web |
| 5 | room60_logic_conflicts | 1,660 | Business-Logic |
| 6 | room61_inconsistent_files | 1,700 | Crypto |
| 7 | room62_race_upload | 1,740 | Business-Logic |
| 8 | room63_context_logic | 1,780 | Binary |
| 9 | room64_async_exploit | 1,820 | Cloud |
| 10 | room65_shadow_api | 1,860 | Web |
| 11 | room66_pre_exam | 1,900 | Binary |
| 12 | room67_microservice_confusion | 1,940 | Identity |
| 13 | ai04_sysprompt_leak | 1,980 | AI |
| 14 | sc02_sig_bypass | 2,020 | Supply-Chain |
| 15 | do02_waf_bypass | 2,060 | Defense-Ops |
| 16 | bin02_vm_bytecode | 2,100 | Binary |
| 17 | crypto02_nonce_reuse | 2,140 | Crypto |
| 18 | room68_internal_graph | 2,180 | Network |
| 19 | room69_race_logic | 2,220 | Business-Logic |
| 20 | room70_permission_failure | 2,260 | Identity |
| 21 | room71_enterprise_pentest | 2,300 | Crypto |
| 22 | room72_adb_escape | 2,340 | Mobile |
| 23 | room73_final_exam | 2,380 | Network |
| 24 | room74_android_enterprise | 2,420 | Mobile |
| 25 | room75_blackbox_reality | 2,460 | Recon |
| 26 | room80_capstone_final | 2,500 | Identity |

## Elite - 21 لاب، 68,250 نقطة

- الأفكار: no brief: stale trust, historical artifacts, tenant isolation, CI/CD, deception
- الامتحان: `e4_elite_exam` (4,000 نقطة)
- محور الامتحان: خطوات 6، غموض المدخل 3، مصادر 4

| # | اللاب | النقط | الفكرة |
|---|---|---|---|
| 1 | e1_alias_graphql | 2,500 | Web |
| 2 | e2_double_spend | 2,575 | Business-Logic |
| 3 | e3_quiet_ledger | 2,650 | Web |
| 4 | bb05_ci_ghost_pipeline | 2,725 | Supply-Chain |
| 5 | bb06_corp_chat_leak | 2,800 | Recon |
| 6 | e5_ghost_employee | 2,875 | Identity |
| 7 | e6_forgotten_slides | 2,950 | Recon |
| 8 | e7_dns_graveyard | 3,025 | Network |
| 9 | e8_js_archaeology | 3,100 | Web |
| 10 | e9_canarycorp | 3,175 | Defense-Ops |
| 11 | e10_build_leak | 3,250 | Supply-Chain |
| 12 | e11_pattern_mining | 3,325 | Identity |
| 13 | ai05_model_exfil | 3,400 | AI |
| 14 | e12_noise_hell | 3,475 | Defense-Ops |
| 15 | sc03_lockfile_tamper | 3,550 | Supply-Chain |
| 16 | e13_cloud_footprint | 3,625 | Cloud |
| 17 | do03_honeytoken | 3,700 | Defense-Ops |
| 18 | e14_cert_time_machine | 3,775 | Network |
| 19 | e15_blackglass | 3,850 | Recon |
| 20 | e16_shadow_board | 3,925 | Identity |
| 21 | e4_elite_exam | 4,000 | Business-Logic |

