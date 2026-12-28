# Home Assistant across three homes

[Project index](README.md) · [Original post](https://community.home-assistant.io/t/1041284/1) · 2026-12-25

> The Git hook below illustrates a local review workflow. It assumes a trusted host and protected approval records. The excerpt is incomplete and is not a standalone security control.

I did not plan to build a mini datacenter for my houses. It started with one Home Assistant box, then grew into **three properties**, a **5-node NUC cluster**, **17 MikroTiks**, **5 Roombas**, real-time **solar + home battery + dual-EV load-shedding**, local **OpenVINO camera AI**, **30+ self-hosted portals**, and a **4-model AI operations layer** (including a local RTX 4090) guarded by a Git hook that blocks even `--no-verify`.

| Layer | What runs in production |
|---|---|
| **Homes** | **3 independent Home Assistant instances** (Main Home, 2-unit Apartment, Country Home) |
| **Compute** | **5-node NUC cluster** + Synology NAS + **local RTX 4090 PC** (100% LAN private AI) |
| **Network** | **17 MikroTiks** (site-to-site VPN + **60 GHz PtP radio links** + **Starlink recursive failover**), UniFi, AdGuard Home |
| **Energy & EV** | Solar + BYD battery (Modbus + API fallback), **2 EVs**, daily **utility bill reconciliation**, **staged load-shedding + auto re-arm** |
| **Robotics & Vision** | **5 iRobot Roombas** (custom vector map portal) + **Frigate NVR** on Intel Iris Xe (**OpenVINO**, zero cloud) |
| **Resilience** | Nightly **3-2-1 encrypted backups** (NUC + NAS + Proton Drive) + UPS/NUT + daily ClamAV + **offline SOS recovery kit** |
| **AI Operations** | **Claude + Gemini + Codex + Local Qwen** with an automated daily **Quota Router** + **Critical-Zone Git Lock** |

*(Privacy note: all diagrams and UI mockups below use sanitized sample data and a fictional floorplan. No real IPs, addresses, plates, or physical security layouts are included.)*

---

## 1. The Architecture: Treat 3 Homes Like Real Infrastructure

![01-architecture](architecture-01.jpeg)

The first rule was **zero single points of failure across properties**. Each home runs its own local Home Assistant instance so lights, climate, irrigation, pool, and energy keep running even if the internet or VPN drops:

- **Main Home:** solar inverter + BYD home battery, 2 EVs + smart chargers, climate, blinds, irrigation, hot water, towel warmers, full media room, and **5 Roombas**.
- **Apartment (2 units):** independent climate, media, and dedicated wall panels.
- **Country Home:** pool, irrigation, climate, lighting, and **dual-WAN recursive failover** (a 60 GHz point-to-point radio link as primary WAN, automatically failing over to satellite if the link drops).

A central **Master NUC** ties everything together over private site-to-site VPNs, serves **30+ lightweight local portals** behind a single LAN gateway, and runs read-only health monitors across the whole fleet.

---

## 2. Zero-Dependency Wall Tablet, Multimedia Glass UI & "Never Trip the Breaker" Energy

![02-kitchen-tablet-mockup](architecture-02.jpeg)

### Why we ditched nested Lovelace tabs on the kitchen wall
Every time a HACS update broke a card or the family had to hunt through 5 tabs on the kitchen PoE tablet, adoption dropped. So we built a **native ES-module Lovelace panel (`type: panel`) with zero external runtime dependencies** and **zero scrolling** in landscape mode.

Everything the family actually checks lives on one frosted dark-glass screen:
- **Live Energy & BYD Battery flow** (real-time Modbus primary, SolarNet API fallback)
- **Both EVs at a glance** (SoC, range, live charging kW, charger state)
- **All 5 Roombas** (status, battery, bin-full warning, instant Start / Pause / Dock)
- **Kitchen AC controls & live power headroom**

We carried the exact same dark-glass aesthetic into a **Multimedia Studio panel** (unifying LG webOS TVs, soundbars, Android TV Shields, and Denon AVR into one clean remote) and an ambient **Living Room TV status dashboard**.

### The automation that actually pays for itself: staged load-shedding + bill matching
In Europe, running two EV chargers, heat pumps, water heaters, and kitchen appliances at the same time will trip your smart meter's contracted power limit fast. Underneath the dashboard, Home Assistant runs:
1. **Time-of-use battery scheduling** tuned to electricity tariff periods.
2. **Staged emergency load-shedding with automatic re-arm:** when total house draw approaches our contracted ceiling, HA sheds heavy loads in priority stages before the meter trips, and safely re-arms them once load drops.
3. **A dedicated Solar & Tariff Reconciliation portal** that calculates daily real energy cost and cross-checks our actual kWh against the utility invoice.

---

## 3. Managing 5 Roombas Without Fighting the iRobot App

![03-roombas-portal-mockup](architecture-03.jpeg)

Running **five iRobot vacuums** across multiple floors made it painful to jump between Home Assistant and the iRobot app just to see what actually got cleaned or which robot got stuck.

Instead of overloading HA, a small read-only Python portal on the Master NUC merges:
- **Live Home Assistant state** (status, battery, charging, bin-full alerts, runtime hours)
- **Vector room maps, per-room coverage metrics, and mission history**

One screen shows the entire 5-robot fleet, recent routes, and coverage gaps without modifying HA's core vacuum integration.

---

## 4. 17 MikroTiks, Live Mini-SOC, Local OpenVINO Frigate & 5-Node Cluster Resilience

![05-network-cluster-soc](architecture-04.jpeg)

Domotics is only as solid as the network and hardware underneath it:

- **17 MikroTiks + Mini-SOC:** a custom topology & audit portal tracks all 17 routers, switches, 60 GHz PtP links, and VPN tunnels, paired with a live **Mini-SOC** watching syslog, VPN tunnel state, and **UniFi** (5 switches + 5 APs, nightly `.unf` backups), plus **AdGuard Home** (DoH/DoT, zero SPOF).
- **Local AI Vision & 4K Media:** **Frigate NVR** runs local person detection on Intel Iris Xe (**OpenVINO**, zero cloud subscriptions) with instant Telegram photo alerts and a searchable event-history portal, alongside **Emby 4K** (Intel Quick Sync Direct Play) and automated media sorting.
- **5-Node Cluster & 3-2-1 Encrypted Backups:** one dashboard monitors CPU, RAM, disk, RAID, temps, UPS/NUT status, and daily **ClamAV** scans across all 5 NUCs. Every night, encrypted backups of all 3 HA homes, router configs, and Git bundles sync to **3 places**: the Master NUC, a local **Synology NAS**, and **Proton Drive**, backed by an **offline SOS recovery kit** (so losing a NUC doesn't mean rebuilding from memory).

---

## 5. One LAN Launchpad, Isolated Health Telemetry & a 4-Model AI Operations Layer

![06-ai-fleet-hub](architecture-05.jpeg)

Beyond classic home automation, the same local gateway hosts our daily-life self-hosted apps and the AI layer that helps maintain everything:

- **Private Health Dashboard (deliberately kept OUT of HA):** pulls local wearable ring telemetry over **mutual TLS** into its own password-protected local service + weight/habit journal. Health data never touches HA's shared `recorder` or wall tablets.
- **Family & Everyday Tools:** a custom kids' multiplication game, a boat maintenance/paperwork tracker, private car-market & classifieds price-drop radars (with import tax math), a daily task board, self-hosted exam-prep apps, and read-only analytics portals.
- **4-Model AI Stack + Automatic Quota Router:** we run **Claude, Gemini, and Codex** alongside a **local Qwen model on an RTX 4090 PC** (strictly for private documents that never leave the LAN). A daily **Quota Router** tracks 5-hour and weekly usage windows across providers, rebalances who coordinates, who codes, and who reviews, and surfaces live threads and token usage on a read-only **AI Fleet Board**.

---

## 6. The Part That Saved Us Most: AI-Guarded HA Deployments (`reference-transaction` Git Hook)

![04-ai-critical-zone-flow](architecture-06.jpeg)

Using AI coding agents to build dashboards and automations is incredible — right up until an agent forgets a written rule and edits a live Home Assistant script directly on `main`.

That actually happened to us once (luckily on a harmless read-only price alert). Instead of just adding another bold sentence to `AGENTS.md`, **all 4 models voted in committee** and built an **automated Critical-Zone lock** covering every script that writes to Home Assistant (panel deployers, automation tooling, and the lock itself):

1. **Isolated `git worktree`:** agents never edit protected files on `main`.
2. **Dry-run tests:** mandatory test pass with **zero real side effects** (no HA writes, no Telegram alerts).
3. **Cross-model review:** a *different* AI model audits the diff independently (`Claude <-> Gemini`, third model if they disagree).
4. **Human OK + exact SHA lock:** once I approve, a small helper records the exact `(base_sha, target_sha)` pair.
5. **`reference-transaction` Git hook:** intercepts *every* movement of `refs/heads/main` — commits, merges, resets, `update-ref`, and even **`--no-verify`** — and blocks it cold unless that exact `(base_sha, target_sha)` was approved.

We red-teamed it right after installing by attempting a direct low-level `git update-ref` into a protected path, and it rejected it cleanly without touching `main`.

<details><summary>Click to expand: minimal sanitized pattern of the reference-transaction Git guard (~30 lines)</summary>

```sh
#!/bin/sh
# .git/hooks/reference-transaction
# Fires before Git updates any ref (blocks commit, merge, reset, update-ref, even --no-verify)
[ "$1" = "prepared" ] || exit 0
exec python3 -B tools/critical_zone_guard.py hook
```

```python
# tools/critical_zone_guard.py (core check excerpt)
import fnmatch, json, subprocess, sys
from pathlib import Path

PROTECTED = ("ha_deploy/*", "ha_automations/*", "tools/critical_zone_guard.py")
MAIN_REF = "refs/heads/main"
APPROVED_LOG = Path(".git/critical-zone/approved.jsonl")

def git(*args):
    return subprocess.run(["git", *args], check=True, capture_output=True, text=True).stdout.strip()

def touches_protected(old_sha, new_sha):
    files = git("diff", "--no-renames", "--name-only", "-z", old_sha, new_sha).split("\0")
    return [f for f in files if f and any(fnmatch.fnmatch(f, p) for p in PROTECTED)]

def is_approved(old_sha, new_sha):
    if not APPROVED_LOG.exists():
        return False
    return any(
        (d := json.loads(line))["base"] == old_sha and d["sha"] == new_sha
        for line in APPROVED_LOG.read_text().splitlines() if line
    )

for line in sys.stdin:
    old_sha, new_sha, ref = line.split()
    if ref != MAIN_REF:
        continue
    hit = touches_protected(old_sha, new_sha)
    if hit and not is_approved(old_sha, new_sha):
        print("BLOCKED: unapproved change in protected HA paths:", ", ".join(hit), file=sys.stderr)
        sys.exit(1)
```

*(It is a local guardrail built to stop careless mistakes, not a hostile root user — and binding approval to both `base` and `sha` also stops accidental rollbacks to an older approved commit.)*

</details>

---

## Four Hard-Earned Lessons

1. **Read-only portals and HA writers never mix.** Status screens should never hold write tokens or modify Home Assistant state.
2. **Keep deeply personal data out of shared HA.** Health telemetry and private documents live on isolated mTLS services and a local GPU, never in HA's recorder or external clouds.
3. **If a mistake happens twice, enforce it with code, not prose.** A 30-line Git hook beats ten paragraphs in a README.
4. **A backup without a recovery playbook is wishful thinking.** Nightly encrypted 3-2-1 backups + an offline recovery checklist beat any dashboard tweak.

If anyone wants a deeper dive on any piece — the zero-dependency Lovelace ES-module panel, the staged EV/BYD load-shedding logic, the MikroTik Mini-SOC, or the multi-model AI Git guard — drop a comment and I'll happily share more details!
