# Two charging sessions

[Project index](README.md) · [Original post](https://community.home-assistant.io/t/1037372/20) · 2026-12-27

Thanks for explaining how you separate EV charging from the household forecast. My own load history still includes past charging sessions, so your example of one overnight charge skewing the forecast for the rest of the week really resonated with me.

I have a Fronius GEN24 with a BYD battery, a second PV inverter (Deye) and two EV chargers (Wattpilot and Vevor). I haven't tested your beta, but here's a scenario I'd be curious to try with the planner.

Suppose one car is on a schedule and the second starts charging unexpectedly. The meter shows 6.8 kW of grid import while the BYD is supplying 1.1 kW. If the battery stops discharging, import could jump to 7.9 kW. I use that estimate when deciding whether to increase the Wattpilot current.

When the second car starts, does the planner update the home battery plan straight away, or does it wait for the next planning cycle? Can it account for both charging sessions separately?

I've described [how I handle the two chargers in Home Assistant](https://community.home-assistant.io/t/1041406) in section 4, in case the example is useful. Thanks for sharing your work!

---

# Per-phase headroom

[Project index](README.md) · [Original post](https://community.home-assistant.io/t/1037372/26) · 2026-12-28

Thanks `@xaxix` — really glad the write-up was useful, and great to see grid import limiting already on the v2.1 roadmap!

On your question: **both a total limit and an optional per-phase limit** would be ideal for a three-phase setup like mine.

- A **total limit** catches the balanced case (e.g. all three phases around 3 kW each — none looks high individually, yet total import is already at 9 kW).
- A **per-phase limit** catches unbalanced single-phase stacking. In my setup, both the Vevor and single-phase Wattpilot can draw from L1 at the same time. Total import might only be ~7 kW while L1 is already close to its limit, so adding even a balanced three-phase battery charge on top can push L1 over its threshold.

Keeping a single total limit as the simple default, with optional per-phase sensors + per-phase limit, feels like the cleanest UX. For a balanced 3-phase inverter (like a Fronius GEN24), the allowed battery charge power would simply be `min(total_headroom, 3 * lowest_phase_headroom)` (or just the inverter's own phase headroom for a 1-phase hybrid inverter). One small implementation tip from my own rules: make sure to subtract the battery's *current* grid-charging power from the measured grid import (plus a bit of hysteresis) when computing headroom, otherwise the planner can oscillate between pausing and restarting once it hits the cap.

Also, thanks for the 200 W detail on the Vevor sensor in your previous reply — that's a very helpful catch. Right now my raw HA template sensor can show brief phantom spikes above 200 W when a cloud passes and the Wattpilot throttles down faster than the car API updates. I already filter those out in my dashboard, so I'd mirror that filter into a clean HA sensor first.

I've just started a one-month shadow-mode test of my own optimiser (with separate EV tracking, per-inverter PV forecasts and daytime re-optimisation). Trying your "Recommend only" mode alongside it once I clean up that Vevor sensor sounds like a great, zero-risk way to compare both on the same real days!
