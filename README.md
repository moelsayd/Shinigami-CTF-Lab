<div align="center">

<img src="docs/img/lab-running.png" alt="Terminal: labctl rooms listing the Easy labs, then labctl start room1_web_enum starting a target on localhost:34227" width="880">

<h1>Shinigami CTF Lab</h1>

<p><b>110 offline offensive-security labs on five levels, built for Termux, Linux and VMs.</b><br>
No Docker, no cloud, no internet after setup. Every flag is generated on your own machine.</p>

<p>
<a href="LICENSE"><img alt="License: MIT" src="https://img.shields.io/badge/license-MIT-3fb950?style=flat-square"></a> 
<a href="#levels"><img alt="110 labs" src="https://img.shields.io/badge/labs-110-1f6feb?style=flat-square"></a> 
<a href="#levels"><img alt="5 levels" src="https://img.shields.io/badge/levels-5-8957e5?style=flat-square"></a> 
<a href="#install"><img alt="Platforms: Termux and Linux" src="https://img.shields.io/badge/platforms-Termux%20%7C%20Linux-d29922?style=flat-square"></a> 
<a href="#how-flags-work"><img alt="Runs offline" src="https://img.shields.io/badge/network-offline%20after%20setup-0d9488?style=flat-square"></a> 
<a href="labctl"><img alt="Python 3.8 or newer" src="https://img.shields.io/badge/python-3.8%2B-3776ab?style=flat-square"></a>
</p>

</div>

## Contents

- [What this is](#what-this-is)
- [Features](#features)
- [Screenshots](#screenshots)
- [Levels](#levels)
- [Install](#install)
- [Commands](#commands)
- [How flags work](#how-flags-work)
- [Rules](#rules)
- [What is not in this repository](#what-is-not-in-this-repository)
- [Documentation](#documentation)
- [License](#license)
- [Author](#author)

## What this is

A self-hosted practice range: 110 small vulnerable targets that run on the machine you already have - an Android phone under Termux, a Linux laptop, or a VM. Each lab is a *room* with a short brief, one or more services to attack, a flag to capture, and hints that cost points if you need them.

The engine, `labctl`, owns everything around the rooms. It copies a room into a private runtime directory, writes your flag into that copy, picks free ports, starts the service, and records the solve. Rooms unlock in order, and the last room of each level is a comprehensive exam on that level.

Everything stays on `127.0.0.1`. There is no account to create, no server to reach, and nothing to pay for.

## Features

- **110 labs on five levels** - 163,850 points in total, each level closed by an exam room.
- **Runs where you already are** - Termux on the phone, any Linux box, or a VM. No Docker, no Kubernetes, no cloud account.
- **Offline after setup** - every service binds to `127.0.0.1`; nothing calls out.
- **Python standard library only** - `labctl` imports nothing outside the stdlib. External tools are optional and only some rooms ask for them: `curl`, `nc`, `sqlite3`, `unzip`, `openssl`, `nmap`, `gobuster`, `strings`. `./labctl doctor` prints which ones are missing.
- **Per-install flags** - no flag is stored in this repository. Each one is derived from `~/.shinigami-labs/install.key`, created on your machine at first run.
- **Signed progress** - `progress.json` carries an HMAC over your solves. Editing it by hand is rejected instead of counting as a solve.
- **Clean rooms, fresh ports** - every start copies the room to `~/.shinigami-labs/runtime/<room>`, injects your flag and allocates free ports. Your clone stays untouched and restarts are reproducible.
- **Hints with a price** - each hint takes a percentage of the room's points, and the scoreboard keeps the difference visible.
- **Twelve skill areas** - Web 37, Identity 16, Network 9, Business Logic 8, Recon 5, Mobile 5, AI 5, Cloud 5, Crypto 5, Defense Ops 5, Binary 5, Supply Chain 5.

## Screenshots

`./labctl rooms` lists every lab with its state, then `./labctl start room1_web_enum` copies it to the runtime directory, picks a free port and reports the target as healthy:

<img src="docs/img/lab-running.png" alt="labctl rooms output for the Easy level, then labctl start room1_web_enum reporting a lab running on localhost:34227" width="880">

`./labctl levels` shows the gate: Easy open, the next four levels locked until the level before them is complete.

<img src="docs/img/levels.png" alt="labctl levels output: Easy 18 rooms open, Medium 23, Medium-Advanced 22, Hard 26 and Elite 21 rooms locked" width="880">

## Levels

| Level | Labs | Points | Final exam | What it trains |
|:--|--:|--:|:--|:--|
| **Easy** | 18 | 4,500 | `room18_final_exam` | enumeration, default credentials, exposed files, LFI |
| **Medium** | 23 | 13,800 | `room36_medium_final` | JWT, SSRF, SQL injection, upload chains, plus single labs on AI assistants, cloud metadata, crypto and log forensics |
| **Medium-Advanced** | 22 | 25,300 | `room55_final_exam` | logic flaws, blind inference, real pivots across services, race conditions, a capstone and a compiled-binary gate |
| **Hard** | 26 | 52,000 | `room80_capstone_final` | authorization drift, token replay, cache poisoning, schema mismatch, internal graph pivoting, Android/ADB escape, WAF bypass, enterprise ambiguity |
| **Elite** | 21 | 68,250 | `e4_elite_exam` | no brief: CI/CD pipeline leaks, corporate chat leaks, DNS archaeology, employee pattern mining, tenant isolation, cloud footprint, defense operations |
| **total** | **110** | **163,850** | | |

Rooms unlock in order inside a level, and a level opens when the one before it is finished, exam included. Each level below lists every room, in the order it unlocks.

<details>
<summary><b>Easy</b> - 18 labs, 4,500 points, exam <code>room18_final_exam</code></summary>

One idea per lab, one obvious entry point. Built to teach the rhythm: enumerate, read, follow the hint.

| # | Room | Title | Points |
|--:|:--|:--|--:|
| 1 | `room1_web_enum` | Web Enumeration | 100 |
| 2 | `room2_service_fingerprint` | Service Fingerprinting | 118 |
| 3 | `room3_hidden_dir` | Hidden Directory | 135 |
| 4 | `room4_weak_login` | Weak Login | 153 |
| 5 | `room5_info_leak` | Info Leakage | 171 |
| 6 | `room6_robots` | Robots.txt Discovery | 188 |
| 7 | `room7_cmd_inj` | Command Injection | 206 |
| 8 | `room8_open_dir` | Open Directory Listing | 224 |
| 9 | `room9_api_manip` | API Manipulation | 241 |
| 10 | `room10_weak_ssh` | Weak SSH Simulation | 259 |
| 11 | `room11_hint_leak` | Default Creds + Hint Leak | 276 |
| 12 | `room12_git_exposure` | Git Exposure | 294 |
| 13 | `room13_combo_exploit` | Combo Exploit | 312 |
| 14 | `room14_backup_hunt` | Backup Extension Hunting | 329 |
| 15 | `room15_header_leak` | HTTP Header Leak | 347 |
| 16 | `room16_lfi_easy` | LFI Easy | 365 |
| 17 | `room17_adb_sim` | Open ADB Port | 382 |
| 18 | `room18_final_exam` | Easy Final Exam | 400 |

</details>

<details>
<summary><b>Medium</b> - 23 labs, 13,800 points, exam <code>room36_medium_final</code></summary>

Each lab chains two or three small steps. The exam room combines everything the level taught.

| # | Room | Title | Points |
|--:|:--|:--|--:|
| 1 | `room19_multi_leak` | Multi-Stage Leak Chain | 400 |
| 2 | `room20_js_hidden_admin` | Hidden Admin via JS | 418 |
| 3 | `room21_jwt_auth` | Weak JWT | 436 |
| 4 | `room22_combo_attack` | Combo Attack | 455 |
| 5 | `room23_env_exposure` | Exposed .env | 473 |
| 6 | `room24_mass_assignment` | Mass Assignment | 491 |
| 7 | `room25_blind_enum` | Blind Error SQLi | 509 |
| 8 | `room26_file_upload` | Upload + SQLi → RCE | 527 |
| 9 | `room27_internal_api` | Internal Endpoint Exposure | 545 |
| 10 | `room28_password_reuse` | Password Reuse + Pivoting | 564 |
| 11 | `room29_real_chain` | Web → SSH → Escape | 582 |
| 12 | `room30_chained_exploit` | SSRF + Internal Services | 600 |
| 13 | `room31_ssrf_internal` | SSRF Filter Bypass | 618 |
| 14 | `ai01_prompt_injection` | Assistant Guard Bypass | 636 |
| 15 | `room32_path_traversal` | Path Traversal System Leak | 655 |
| 16 | `ai02_rag_poison` | Poisoned Runbook | 673 |
| 17 | `room33_race_login` | Race Condition Login | 691 |
| 18 | `do01_log_forensics` | Two Accepted Logins | 709 |
| 19 | `room34_full_pentest` | Full Pentest Sim | 727 |
| 20 | `cloud01_imds_role` | Role Credentials on the Instance | 745 |
| 21 | `room35_insecure_apk` | Insecure APK Analysis | 764 |
| 22 | `crypto01_weak_rsa` | Textbook Cube | 782 |
| 23 | `room36_medium_final` | Medium Final Exam | 800 |

</details>

<details>
<summary><b>Medium-Advanced</b> - 22 labs, 25,300 points, exam <code>room55_final_exam</code></summary>

The target stops announcing itself. You have to infer the surface from partial evidence.

| # | Room | Title | Points |
|--:|:--|:--|--:|
| 1 | `room37_shadow_leak` | Shadow Data Leak | 800 |
| 2 | `room38_frontend_attack` | Frontend Attack Surface | 833 |
| 3 | `room39_jwt_boundary_break` | JWT Trust Boundary Break | 867 |
| 4 | `room40_api_expansion` | API Surface Expansion | 900 |
| 5 | `room41_cloud_misconfig` | Cloud Misconfiguration | 933 |
| 6 | `room42_business_logic` | Business Logic PrivEsc | 967 |
| 7 | `room43_blind_inference` | Blind System Inference | 1,000 |
| 8 | `room44_file_upload_rce` | Upload → Execution Chain | 1,033 |
| 9 | `room45_dev_endpoints` | Internal Dev Exposure | 1,067 |
| 10 | `room46_cross_service_reuse` | Cross-Service Reuse | 1,100 |
| 11 | `room47_true_pivot` | True Pivot Attack Chain | 1,133 |
| 12 | `room48_full_pentest_chain` | Full Web → System Chain | 1,167 |
| 13 | `room49_logic_exploitation` | Logic-Based Exploitation | 1,200 |
| 14 | `room50_ssrf_cloud_pivot` | SSRF → Cloud Pivot | 1,233 |
| 15 | `room51_path_traversal_chain` | Traversal → System Exposure | 1,267 |
| 16 | `room52_race_idor_bypass` | Race Condition + IDOR | 1,300 |
| 17 | `room53_adb_api_bypass` | ADB + Burp + JWT | 1,333 |
| 18 | `ai03_tool_abuse` | Agent Tool Escape | 1,367 |
| 19 | `sc01_dependency_confusion` | Name Collision Build | 1,400 |
| 20 | `room54_capstone` | Enterprise Capstone | 1,433 |
| 21 | `bin01_pyc_reverse` | Compiled License Gate | 1,467 |
| 22 | `room55_final_exam` | Medium-Advanced Final Exam | 1,500 |

</details>

<details>
<summary><b>Hard</b> - 26 labs, 52,000 points, exam <code>room80_capstone_final</code></summary>

Ambiguous, multi-service, and unforgiving. Several labs are built to look like a real incident, noise included.

| # | Room | Title | Points |
|--:|:--|:--|--:|
| 1 | `room56_hard_partial_exposure` | Partial Exposure | 1,500 |
| 2 | `room57_auth_drift` | Authorization Drift | 1,540 |
| 3 | `room58_token_desync` | Token Replay | 1,580 |
| 4 | `room59_ghost_endpoints` | Host Header Cache Poisoning | 1,620 |
| 5 | `room60_logic_conflicts` | Business Logic Conflicts | 1,660 |
| 6 | `room61_inconsistent_files` | Inconsistent File Access | 1,700 |
| 7 | `room62_race_upload` | API Schema Mismatch | 1,740 |
| 8 | `room63_context_logic` | Conditional Logic Injection | 1,780 |
| 9 | `room64_async_exploit` | Async Processing Exploit | 1,820 |
| 10 | `room65_shadow_api` | Shadow Internal API | 1,860 |
| 11 | `room66_pre_exam` | Hard Practical Challenge | 1,900 |
| 12 | `room67_microservice_confusion` | Microservice Identity Confusion | 1,940 |
| 13 | `ai04_sysprompt_leak` | Two Answer Paths | 1,980 |
| 14 | `sc02_sig_bypass` | Legacy Signing Key | 2,020 |
| 15 | `do02_waf_bypass` | Decoded Twice | 2,060 |
| 16 | `bin02_vm_bytecode` | Four-Byte Records | 2,100 |
| 17 | `crypto02_nonce_reuse` | One Nonce, Two Sessions | 2,140 |
| 18 | `room68_internal_graph` | Internal Graph Pivoting | 2,180 |
| 19 | `room69_race_logic` | Race + Logic Hybrid | 2,220 |
| 20 | `room70_permission_failure` | Permission Propagation Failure | 2,260 |
| 21 | `room71_enterprise_pentest` | Enterprise Ambiguous Pentest | 2,300 |
| 22 | `room72_adb_escape` | ADB Escape & PrivEsc | 2,340 |
| 23 | `room73_final_exam` | EclipseCorp Capstone | 2,380 |
| 24 | `room74_android_enterprise` | Compromised Android Enterprise | 2,420 |
| 25 | `room75_blackbox_reality` | Blackbox Reality Simulation | 2,460 |
| 26 | `room80_capstone_final` | Hard Final Exam | 2,500 |

</details>

<details>
<summary><b>Elite</b> - 21 labs, 68,250 points, exam <code>e4_elite_exam</code></summary>

No scenario text. A thin lead, a lot of open space, and one flag at the end.

| # | Room | Title | Points |
|--:|:--|:--|--:|
| 1 | `e1_alias_graphql` | Alias | 2,500 |
| 2 | `e2_double_spend` | Double Spend | 2,575 |
| 3 | `e3_quiet_ledger` | Quiet Ledger | 2,650 |
| 4 | `bb05_ci_ghost_pipeline` | CI Ghost Pipeline | 2,725 |
| 5 | `bb06_corp_chat_leak` | Corp Chat Leak | 2,800 |
| 6 | `e5_ghost_employee` | Ghost Employee | 2,875 |
| 7 | `e6_forgotten_slides` | Forgotten Slides | 2,950 |
| 8 | `e7_dns_graveyard` | DNS Graveyard | 3,025 |
| 9 | `e8_js_archaeology` | JS Archaeology | 3,100 |
| 10 | `e9_canarycorp` | CanaryCorp | 3,175 |
| 11 | `e10_build_leak` | The Build Leak | 3,250 |
| 12 | `e11_pattern_mining` | Employee Pattern Mining | 3,325 |
| 13 | `ai05_model_exfil` | Embedding Proxy Leak | 3,400 |
| 14 | `e12_noise_hell` | Operational Noise Hell | 3,475 |
| 15 | `sc03_lockfile_tamper` | Unverified Git Dependency | 3,550 |
| 16 | `e13_cloud_footprint` | Cloud Footprint Hunt | 3,625 |
| 17 | `do03_honeytoken` | Bait in the Dump | 3,700 |
| 18 | `e14_cert_time_machine` | Certificate Time Machine | 3,775 |
| 19 | `e15_blackglass` | BlackGlass | 3,850 |
| 20 | `e16_shadow_board` | The Shadow Board | 3,925 |
| 21 | `e4_elite_exam` | Elite Final Exam | 4,000 |

</details>

A generated copy of the same ladder, with the focus of each room, is in [`docs/LADDER.md`](docs/LADDER.md).

## Install

### Termux (Android)

```bash
pkg update && pkg install -y python git curl netcat-openbsd sqlite
git clone https://github.com/moelsayd/Shinigami-CTF-Lab ~/ctf-labs
cd ~/ctf-labs
./labctl doctor
./labctl
```

### Linux

```bash
# Debian / Ubuntu / Kali
sudo apt update && sudo apt install -y python3 git curl netcat-openbsd sqlite3

# Fedora / RHEL
sudo dnf install -y python3 git curl nmap-ncat sqlite

git clone https://github.com/moelsayd/Shinigami-CTF-Lab ~/ctf-labs
cd ~/ctf-labs
./labctl doctor
./labctl
```

The clone directory name does not matter: `labctl` and `launcher.sh` work from wherever they live. The first run creates `~/.shinigami-labs/install.key` (mode `600`) and the runtime directory next to it. `doctor` is the quickest way to see what the machine is missing before you start.

Optional, for the rooms that use them: `nmap`, `gobuster`, `openssl`, `unzip`, `strings`.

## Commands

| Command | What it does |
|:--|:--|
| `./labctl` or `./labctl menu` | interactive menu (what `./launcher.sh` opens) |
| `./labctl levels` | the five levels: room count, open or locked |
| `./labctl rooms` | every room with its state: `[x]` solved, `[ ]` open, `[L]` locked |
| `./labctl rooms Easy` | one level only (also `--json` for scripting) |
| `./labctl info room61` | brief, tasks, skills and the live port of a room |
| `./labctl start room61` | start the target on a free port |
| `./labctl restart room61` | restart it |
| `./labctl status` | what is running, and on which port |
| `./labctl stop` | stop the running room (or name one) |
| `./labctl hint room61` | take the next hint - it costs points |
| `./labctl hints room61` | hints you already unlocked |
| `./labctl submit room61 THM{...}` | submit a flag |
| `./labctl score` | scoreboard: solved per level, points, total |
| `./labctl doctor` | environment check: python, pty, disk, optional tools |
| `./labctl reset --room room61 --yes` | clear one room's progress |
| `./labctl reset --yes` | clear all progress and stop everything |
| `./labctl ungate` / `./labctl ungate --off` | open every level for practice / put the gate back |

## How flags work

**No flag ships in this repository.** Every flag is derived from `~/.shinigami-labs/install.key`, which is generated on your machine the first time `labctl` runs. Read the source all you like: the flag you need does not exist until your own install creates it.

Rooms never run from the clone. `start` copies the room to `~/.shinigami-labs/runtime/<room>`, swaps in your flag, picks free ports and runs it there, so your working tree stays clean and a restart gives the same lab.

`progress.json` is signed with the same key. Hand-editing it to mark a room solved is rejected, and the signature is checked on load.

Hints are the only thing that lowers a score: each one takes a percentage of the room's points, and the floor is a fifth of the room's value, so a lab solved with hints still counts for something.

## Rules

- **These labs are yours.** Every service binds to `127.0.0.1` and is meant for the machine you are sitting at.
- **Do not expose them.** No port forwarding, no `0.0.0.0`, no LAN or public address. The rooms run deliberately vulnerable code; that is the point, and it is exactly why they stay local.
- **Your targets are your own.** The techniques here belong on systems you own or have written permission to test. Pointing them at anything else is out of scope for this project and illegal in most places.
- **Rebuild-friendly.** Run the labs on a machine you can wipe. Keep the clone and `~/.shinigami-labs` to yourself: the install key is what makes your flags yours.
- **Solve, do not copy.** No flags, keys or solutions are published here, on purpose.

## What is not in this repository

This is the training build. It ships the labs and their services, not the answers:

- no `solve.py` and no `WRITEUP.md` for any room
- no flags, keys or per-install material
- no walkthroughs for any room or exam
- no final exam past the last level

The full build, with the intended path for every room, stays with the author. Working the labs yourself is the whole point of the project.

## Documentation

| File | What is in it |
|:--|:--|
| [`PURPOSE.md`](PURPOSE.md) | what the platform is for, what each level gives a learner, when a level counts as complete |
| [`LEVEL-DESIGN.md`](LEVEL-DESIGN.md) | the pattern behind the levels: one idea per lab, an exam at the end of each |
| [`STANDARD.md`](STANDARD.md) | the rules a room has to meet to count as a lab |
| [`ARCHITECTURE.md`](ARCHITECTURE.md) | how the engine, manifests, flags and ports fit together |
| [`docs/LADDER.md`](docs/LADDER.md) | every room in order, generated from the manifests |
| [`docs/labs-inventory.csv`](docs/labs-inventory.csv) | the same inventory as a spreadsheet |

## License

MIT. See [`LICENSE`](LICENSE).

## Author

**Shinigami Px3** - [@moelsayd](https://github.com/moelsayd)

Built for people who want to learn offense on hardware they already own. If a room is broken, a hint is wrong, or a step is unclear, open an issue.
