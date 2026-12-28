# Read-only Mini-SOC monitoring

[Project index](README.md) · [Original post](https://community.home-assistant.io/t/1041284/3) · 2026-12-26

Thank you so much — I'm genuinely thrilled that you took an interest in this, and best of luck with **AION EMS Zeus**! Adding a decoupled, read-only security layer alongside an EMS makes a ton of sense, and I'd be very happy to help however I can.

Honestly, I couldn't have built, tested, and hardened any of this without the AI models I work with every day (**Claude, Gemini, and Codex** cross-reviewing each other's code and architecture, plus a local **Qwen** on an RTX 4090 for private data), while I steer the goals, constraints, and real-world testing.

Here is an honest breakdown of how our Mini-SOC is actually built today (including its deliberate boundaries), plus a few practical design ideas that may help with Zeus:

### 1. Device discovery and monitoring
We intentionally keep security monitoring **outside Home Assistant** — as a lightweight Python service (mostly stdlib + `maxminddb`, typically ~28 MB RAM under a 150 MB systemd cap) on a separate always-on Linux box — so it never competes with HA's event loop or recorder.

Our current coverage is **inventory-based** (no subnet scanning), combining four simple pieces:
- **Router telemetry (read-only SSH):** a separate collector polls router health, port states, VPN tunnels, and radio links using a dedicated read-only account, and publishes a local JSON snapshot. The SOC reads that snapshot so it adds zero extra SSH load to the routers.
- **Inventory:** built from daily router config exports (including static DHCP leases) plus ICMP reachability checks on known infrastructure. We **don't yet alert on new/unknown LAN devices** — for Zeus, I'd actually build that first from live DHCP leases + ARP.
- **UniFi:** controller `/status` and switch/AP reachability checks only (no Wi-Fi/wired client tracking).
- **AdGuard Home:** runs alongside as a separate DNS filtering layer; its query log is not fed into the correlator today.

For availability alerts we use multi-sample debouncing (to ignore brief blips) and **storm grouping** (when several nodes drop at once, it sends one grouped alert instead of flooding notifications).

### 2. Suspicious outbound traffic, unauthorized access & compromised IoT
I want to be transparent about what our setup catches well vs. where it stops today:

- **Unauthorized access, misconfiguration & admin activity (our main focus):**
  - The SOC runs an allowlisted **UDP syslog receiver** with per-source rate limiting, log rotation, control-character sanitization, credential redaction, and local offline MMDB GeoIP/ASN enrichment. *(Note: source-IP allowlisting on UDP reduces noise, not cryptographic authentication.)*
  - Rules flag grouped authentication failures, logins from unexpected sources, user/password/SSH-key changes, router script/scheduler, firewall, or logging edits made outside known admin sessions, and operational issues like DHCP address allocation failures (including pool exhaustion).
  - A **daily router config diff** catches configuration drift that live rules might miss — simple to implement and high signal.
  - A short sliding-window correlator (loosely modeled on MITRE categories: recon/brute, initial access, persistence, defense evasion, and config change) escalates when several distinct tactics hit the same router, or when one source touches several routers. Those alerts have their own rate-limit budget so ordinary syslog noise doesn't crowd them out, backed by a persistent retry queue. Full disclosure: it is covered by unit tests, not battle-tested against real intrusions.
- **Suspicious outbound connections & compromised IoT (limited today):**
  - Right now this side is mostly **prevention rather than detection**: DNS blocklists and router firewall rules restricting internet/lateral access for certain IoT devices.
  - We don't correlate DNS query logs or firewall drop logs today, and we run **no DPI, Suricata, or Zeek** (zero inline latency or extra single point of failure). A compromised device talking to an unlisted destination could go unnoticed.
  - On the main Linux host we also run a daily incremental ClamAV scan and a read-only daily audit script (listening ports, secret file permissions, failed services, backups, and router config changes).

### 3. Router logs vs. dedicated IDS
It is **primarily MikroTik syslog + read-only SSH telemetry**, alongside UniFi reachability checks, separate DNS filtering, and host-level audits — no dedicated network IDS. For a home/prosumer setup, keeping everything in one lightweight Python daemon has been far easier to keep reliable than maintaining full packet-inspection rulesets.

### 4. Adapting this for other routers, Nabu Casa & an EMS (design suggestions for Zeus)
If I were building this as a reusable module for **AION EMS Zeus**, here is how I'd structure it (note: these last parts are design recommendations, not things we've built for third-party routers or Nabu Casa ourselves):

- **Decouple vendor collectors from a normalized event schema:** have every adapter emit a small common event, e.g.:

      {
        "ts": "2026-12-26T12:00:00Z",
        "source": "router|dns|ha",
        "asset": "gw-1",
        "actor": "...",
        "category": "auth_fail|login|config_change|new_device|dns_block",
        "severity": "info|warn|high",
        "confidence": 0.8
      }

  That lets you support OPNsense, pfSense, OpenWrt, UniFi Gateway, or MikroTik by swapping only the parser/adapter, while keeping correlation and alerting vendor-agnostic. On locked-down consumer routers without remote syslog, you'll have to rely more on **DNS (AdGuard/Pi-hole)**, **passive ARP/DHCP**, or vendor APIs/SNMP.
- **Declare adapter capabilities + last-seen heartbeat:** have each adapter advertise what signals it can actually see and when it last reported, so the UI clearly separates **"no alerts"** from **"no data"**. A detection rule is useless if the upstream log topic never arrives.
- **Phased rollout for an EMS:**
  1. Live inventory + new/unknown device alerts (DHCP/ARP).
  2. Auth failures + config-diff monitoring on gateway/host.
  3. **Per-device destination baseline** for EMS gear (which endpoints an inverter, battery gateway, or EV charger normally talks to, and whether it ever initiates connections to other LAN hosts — a new external destination combined with repeated denied connections is high signal).
  4. NetFlow/IPFIX or mirror-port Zeek/Suricata later only if needed.
- **Nabu Casa remote access:** removes the need for inbound router port forwards, which is great — **but** the router only sees an encrypted outbound tunnel, so **remote login attempts must be detected inside HA itself**. In HA, failed logins produce a log warning and a persistent notification (`http-login`), not a bus event; `user_added`, `user_updated`, and `user_removed` are bus events. Also note that recent HA releases (2026.9+) preserve the real visitor IP through Nabu Casa remote access, whereas older versions reported `127.0.0.1` — worth checking before correlating by IP.
- **Keep alerts strictly advisory:** in an EMS, a security alert or monitoring glitch should **never** interrupt inverter, battery, or EV charging control.

Feel free to ask if you want to dig into any piece of this — I'm more than happy to share sanitized pseudocode for the correlator, the alert-budget/retry queue, or the daily config-diff flow if any of it helps you build Zeus!
