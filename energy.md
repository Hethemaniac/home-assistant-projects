# Solar, battery and two EVs

[Project index](README.md) · [Original post](https://community.home-assistant.io/t/1041406/1) · 2026-12-27

[Run the companion Python lab](https://github.com/Hethemaniac/ha-solar-battery-lab)

Hi everyone!

I'd like to share a project I've been developing around Home Assistant to manage my home energy consumption, solar production, battery storage and electric vehicle charging.

It all started with a relatively simple question.

**How much should I charge my home battery overnight if I don't know exactly how much solar energy I'll produce tomorrow?**

What started as a battery optimisation project gradually evolved into a much more comprehensive energy management system.

Today, it combines solar forecasting, electricity tariffs, historical consumption analysis, battery optimisation, EV charging, three-phase monitoring, automatic load shedding and electricity bill reconciliation.

I thought it might be interesting to share my approach, some of the challenges I've encountered and the lessons I've learned along the way.

I'd also love to hear how other members of the community are solving similar problems.

## 1. My installation

The main components of my system are:

- Fronius GEN24 three-phase hybrid inverter
- Additional Deye solar inverter
- BYD high-voltage battery with a nominal capacity of 19.35 kWh
- Fronius Smart Meter
- Fronius Wattpilot EV charger
- Vevor EV charger
- Two electric vehicles
- Three-phase electricity supply
- Time-of-use electricity tariffs
- Solar export compensation
- Home Assistant
- Python-based forecasting and optimisation
- A custom web dashboard

The system is divided into three main components.

**Home Assistant** manages the equipment, sensors, automations and real-time power control.

**Python** handles historical analysis, weather forecasting, battery simulations and economic optimisation.

**The dashboard** brings everything together and allows me to understand what's happening, why a particular decision was made and whether that decision was actually beneficial.

For privacy reasons, all screenshots in this post have been generated from an offline English version of my dashboard using synthetic demonstration data.

The figures illustrate how the system works and do not represent actual historical financial results.

---

## 2. Real-time energy flow

![Real-time energy flow](energy-01.png)

*Real-time energy flow between both solar inverters, the BYD battery, the house, the electricity grid and the EV chargers. Demonstration data.*

One of the first things I wanted was a clear overview of where the energy was coming from and where it was going.

The dashboard displays:

- Total solar production
- Individual inverter production
- Battery charging and discharging power
- Battery state of charge
- Household consumption excluding EV charging
- Individual grid phase measurements
- Grid imports and exports
- EV charging power (measured on the Wattpilot and estimated on the Vevor)
- Current operating modes

In this example, the energy balance is:

| Energy flow | Power |
|---|---:|
| Fronius solar production | 4.60 kW |
| Deye solar production | 1.80 kW |
| Total solar production | 6.40 kW |
| Household consumption | 1.10 kW |
| EV charging | 3.60 kW |
| Battery charging | 1.20 kW |
| Grid export | 0.50 kW |

One surprisingly important detail was avoiding double-counting.

If EV charging is already included in the total household consumption and I display it as a separate load, I need to subtract it from the household figure.

For the live household calculation, I normally use:

    Household consumption excluding EVs =
        Fronius AC output
        + Deye AC output
        + signed grid power
        - Wattpilot charging power
        - Vevor charging power

Grid imports are positive and exports are negative.

Battery charging and discharging are already reflected in the Fronius AC output, so I don't subtract the battery power again.

Solar production is calculated separately using the Fronius PV generation and the Deye contribution.

If the Deye AC measurement is unavailable while the inverter is producing, the system can fall back to a DC-based estimate.

In real life, the energy balance isn't always perfect because of conversion losses, measurement accuracy and different sensor update intervals.

Understanding the difference between AC measurements, DC measurements and calculated values has been particularly important.

---

## 3. Intelligent overnight battery charging

![Solar forecast and BYD target](energy-02.png)

*Solar production forecast, estimated remaining generation and the overnight BYD charging target. Demonstration data.*

This is probably the part of the project I've spent the most time developing.

Charging the battery to 100% every night is relatively easy.

However, if tomorrow is going to be sunny, doing so may leave very little room for solar production.

That could mean buying electricity overnight and exporting solar energy the following day at a much lower price.

On the other hand, leaving the battery almost empty before a cloudy day could result in expensive grid imports during peak hours.

In the demo, subtracting 20 kWh already generated from the 32 kWh forecast gives 12 kWh remaining. The 60% target was for this morning. Tomorrow's 19 kWh forecast is shown separately.

The target is the state of charge (SoC) I want by the end of the cheap window. Solar can take the battery well above it later. My workday model allows up to 4.5 kW of BYD charging from 04:05 to 08:00. At weekends and on tariff holidays, the model uses automatic mode all day.

1. **Estimate demand and solar.** I use recent working days for the hourly load profile and recent solar production for the shape of the PV curve. I calibrate Forecast.Solar against local production history.
2. **Check the weather.** With at least two usable hourly forecasts from HA, I estimate how much sunlight gets through the clouds. I multiply a clear-day yield by the median of those estimates. With two sources that's just their average. This check can lower an optimistic forecast or replace a missing or stale one. It never raises a valid forecast.
3. **Compare targets.** I simulate 10% through 100% in steps of ten percentage points. For each target I try 60%, 100% and 140% of expected PV, weighted 25%, 50% and 25%. Those weights are my assumptions. I value the energy left above reserve at the off-peak rate after multiplying by discharge efficiency.
4. **Break near ties.** I take the highest target within 1.5 euro cents of the lowest weighted cost, then raise it to 50% if it's lower. If I have no usable forecast or either hourly profile is missing, I fall back to 70%.

For example, if 50% is cheapest, moving to 60% costs an extra 1.2 cents and every higher target is outside that margin, I'll take 60%. I'd rather have the extra energy on a cloudy morning.

The Python job writes the target to an HA helper. It checks the automatic control window and steps aside when manual control is active.

### How the battery and the car share the cheap hours

On working days I split the night into two windows. Here's the sequence in my saved configuration.

| Time | What the BYD controller does |
|---|---|
| 00:05–04:05 | Allow an optional early charge up to the lower of 50% SoC and the day's target, only if the Wattpilot is online, idle and reporting no car. |
| 04:05–08:00 | Work towards the selected target, subject to the 4.5 kW battery charging cap and a separate 7 kW grid import budget. |
| 08:00–14:00 | Let the inverter operate automatically. |
| 14:00–18:00 | Hold back battery discharge for later. |
| From 18:00 | Return to automatic operation. |

The early window requires a recent Wattpilot reading (less than five minutes old) of at least zero but less than 50 W. A car plugging in or a loss of charger telemetry cancels that early charge. This check is specific to the Wattpilot. It doesn't establish that the Vevor is idle.

For a concrete example, say the target is 60% and the BYD starts at 32%. With no car on the Wattpilot, the early window can bring the battery up to 50%. The main window then has ten percentage points left to cover. If the car is already connected, I skip that early top-up. The 60% target can stay the same even though the path to it changes.

The optimiser starts its workday simulation at 04:00 using the available SoC. When I later replay a complete day, I can also model the earlier top-up. On weekends and tariff holidays the automatic planning job skips the workday target update.

## 4. How I manage both EV chargers

![Two EVs and home chargers](energy-03.png)

*Demo — EV A is drawing 3.6 kW from the Wattpilot. EV B is idle on the Vevor. The dashboard estimates 9 kWh across both chargers today.*

I treat three decisions separately. The charger's scheduler decides when a session can run. Home Assistant can trim how much current the Wattpilot is allowed to draw. The battery planner decides how much energy I'd like in the BYD by morning.

### Wattpilot scheduling and solar surplus

The Wattpilot runs its own schedules. I use normal charging in the programmed windows and Eco / surplus charging outside them. Seeing “Default” in HA while a car is waiting for its scheduled slot is expected. I don't keep sending mode changes from HA every time a cloud passes.

The car can draw less than the allowed current. I use the actual draw when deciding how far to reduce the limit in Eco mode. That matters when solar output falls and the charger has already backed off.

### Why grid import alone can mislead me

Imagine the meter shows 6.8 kW of import while the BYD is supplying another 1.1 kW. If the battery stops discharging, the grid could suddenly see about 7.9 kW with no change in appliances or sunshine.

I use this estimate for the single-phase Wattpilot controller:

    Estimated grid import without battery discharge =
        signed grid power + max(BYD discharge power, 0)

The battery term is positive when discharging. Grid export is negative. Charging the BYD is already reflected in the grid reading. This estimate tells me how much the battery is masking, while solar generation still offsets local demand.

### How the single-phase current limit changes

During active single-phase charging, HA adjusts the Wattpilot limit between 6 and 16 A. At roughly 230 V that's about 1.4 to 3.7 kW. One amp is roughly 230 W, which lets me make fairly small adjustments.

| Situation | Response in the saved automation |
|---|---|
| Estimated import at or below 7.05 kW, BYD discharge at or below 100 W, and stable readings | Increase by 1 A, at least 90 seconds between increases. |
| Working day, 04:05–08:00 | Suppress increases while the main BYD charging window is active. Reductions still work. |
| Estimated import above 7.6 kW or L1 above 34 A | Reduce the limit proportionally, with timing checks to avoid reacting repeatedly to the same change. |
| Estimated import at least 8.4 kW, L1 at least 36 A, or stale Modbus data beyond 45 seconds | Request the minimum of 6 A immediately. |

The nominal budget here is 7.5 kW. The gap between the increase and decrease thresholds keeps the current from bouncing up and down. In the 6.8 + 1.1 kW example, the controller sees 7.9 kW and backs off even though grid import alone looks low.

This loop only adjusts the current limit. It doesn't change phases, select a charging mode or stop the session. It's inactive in three-phase operation. The emergency automation described below can separately request single-phase operation. Even at 6 A the car can still draw power, which is why the other load-shedding stages matter.

After the car has been disconnected for a minute, a separate rule can restore the single-phase limit to 16 A. During emergency recovery, I avoid forcing it straight back to 16 A while the controller is managing a connected car.

### Vevor and simultaneous charging

The Vevor is a single-phase load on L1. I monitor it and use alerts. I don't have the same current-control loop for it. If both cars charge together, their combined demand already appears at the grid meter. The Wattpilot is the EV load I can trim, and both chargers can be drawing from L1 at the same time.

**A correction to my original description:** the live Vevor number is inferred. I take the charging power reported by both cars, subtract the measured Wattpilot power and clamp the result at zero.

For example, if the cars report 5.3 kW combined and the Wattpilot reports 3.6 kW, the estimated Vevor contribution is 1.7 kW. That estimate can go wrong when the Wattpilot reacts to a cloud before the vehicle telemetry catches up.

To reduce false readings, the live display suppresses residuals below 1 kW. It also suppresses the residual when the Wattpilot is drawing more than 300 W and at most one car reports charging above 200 W. This can hide a genuinely small load, so I treat a displayed zero with care.

The alert logic has its own confirmation checks. During the off-peak weekend and holiday periods, I care about the BYD unexpectedly discharging into the car. Buying cheap grid electricity then is expected. I also leave the car-to-charger assignment unconfirmed if the available signals conflict.

### What I can actually infer about the cost of a charge

The cars report their SoC and estimated range. For distance added at home, I use charging efficiency and an assumed consumption per 100 km. For the energy source, I work in hourly intervals.

1. Check for counter resets and implausible energy jumps.
2. Allocate up to the hour's net grid imports to EV charging first.
3. Allocate the remaining energy to available direct solar, then to battery discharge.
4. Split the battery contribution using the estimated solar and grid shares of stored energy carried forward from earlier hours.

This is an accounting convention. I can't trace individual electrons to a particular car. If the house and car are both consuming power, another allocation order could give a different solar percentage.

For example, with 4 kWh of EV charging, 1 kWh of net imports, 2 kWh of PV and 1 kWh of battery discharge, the model assigns 1 kWh to the grid, 2 kWh to direct PV and 1 kWh to the battery. If the battery mix is 60% solar, the estimated solar contribution is 2.6 kWh, or 65%.

I compare that with charging entirely at the off-peak price. Solar used by the car costs me the export credit I could have earned. For grid energy stored in the BYD first, I also allow for charging and discharging losses.

The live house figure excludes EVs, but historical demand in the battery planner includes past charging sessions. Adding a full planned session on top could double-count demand. That's one reason I haven't turned this into a departure-time optimiser yet.

## 5. Three-phase monitoring and load distribution

![Three-phase monitor and emergency lockout](energy-04.png)

*Separate demo — L1, L2 and L3 are importing 3.8, 3.0 and 2.5 kW. All three are below the 5.2 kW phase reference, yet total import is 9.3 kW. This snapshot shows the first response, with BYD charging blocked.*

The reverse can happen too. Suppose L1 imports 5.4 kW, L2 imports 1.2 kW and L3 imports 0.9 kW. The total is only 7.5 kW, but L1 is above the dashboard's 5.2 kW warning reference. That's why I look at both the individual phases and the total.

For each phase I track power, current, voltage, direction of flow and the peak over the past 24 hours. I also look at the historical curves and the contribution from each inverter. The Deye feeds one phase, so the net readings can look very different even when the three-phase inverter is generating evenly.

### How I identify which phase an appliance is on

I take a baseline reading on all three phases, switch on a known load, then compare the changes.

| Phase | Before | After | Change |
|---|---:|---:|---:|
| L1 | 850 W | 870 W | +20 W |
| L2 | 650 W | 2,640 W | +1,990 W |
| L3 | 720 W | 735 W | +15 W |

*Illustrative example of a 2 kW appliance.*

I'd tentatively assign that appliance to L2. If the battery, solar output or another appliance changes during the test, I repeat the measurement before saving the assignment. The phase map helps me see which loads are likely to overlap.

### Separating measured phase power from the appliance breakdown

The meter gives me the net flow on each phase. To estimate the load behind it, I add the inverter contribution on that phase. My model splits the GEN24 AC contribution evenly and assigns the Deye contribution to L1. I subtract the known loads and keep the remainder as unassigned load. A large remainder is a reason to check my assumptions.

For the Wattpilot I prefer the reported phase powers. If L2 or L3 shows more than 30 W I treat it as three-phase charging. If those readings are missing, the panel uses the phase setting and total charging power as a fallback. In that case the equal three-way split is an estimate.

### Which threshold am I looking at?

The first version of this post blurred the distinction between the dashboard scale and the automation settings. Here's how I read them now.

| Value | Meaning |
|---|---|
| 5.2 kW per phase | Reference on the dashboard bars and history chart. Crossing it alone doesn't trigger load shedding. |
| 7.0 kW total grid import | Documented budget for overnight BYD charging. The 8.0 kW shown in the first screenshot is a demo value. |
| 7.5 kW estimated import without battery discharge | Nominal budget for the single-phase Wattpilot controller. |
| 7.5 kW on one phase for two minutes | Separate phase notification threshold. |
| 8.5 kW total grid import | The panel warns immediately. The separate notification uses a 30-second delay. |

A phase alert and a current reduction can occur at different times. One looks at sustained active power in watts, the other also watches current in amps. The phase chart helps me investigate the cause.

## 6. Automatic load shedding and recovery

The emergency rules work separately from the dashboard, so the browser doesn't have to be open.

My saved Home Assistant configuration has five stages. On the normal path it checks import again between stages, with 15-second pauses.

1. **Above 9.0 kW for 10 seconds** — request a block on BYD grid charging if it's active and under HA control.
2. **Still above 9.0 kW** — ask the Wattpilot to drop to 6 A on one phase.
3. **Above 9.2 kW** — request that the pool filtration pump and water heaters switch off.
4. **Above 9.4 kW** — request that the heated towel rails switch off.
5. **Above 9.6 kW** — save the state of selected air conditioners and request that they switch off.

A spike above **9.9 kW** triggers the first three requests without the usual delays. The later stages still have their own checks. The EV command here applies to the Wattpilot. I don't assume that the Vevor has also reduced its draw.

### Why releasing the BYD lockout doesn't restart charging

I have two recovery paths. The first is specific to the battery. After at least two minutes, the controller can release the initial battery lockout if three distinct, fresh readings taken 12 seconds apart all put estimated demand without battery discharge below 7.5 kW. The readings must be less than 35 seconds old.

While the wider emergency is still active, the battery schedule holds the BYD at zero power. It doesn't immediately resume grid charging. A second spike can trigger the battery response again.

### Bringing the other loads back

Full recovery checks fresh meter readings and lower grid import. The normal threshold is 6.5 kW. The 7.5 kW exception applies during the inverter's own weekday charging schedule from 04:05 to 08:00 when HA isn't controlling the battery.

There are ten-minute low-import triggers and a periodic recovery check. The periodic path also checks for three continuous minutes below the threshold and stops if demand rebounds or the emergency changes. Loads return in steps so I can check the effect before reconnecting the next one. Three episodes within an hour block automatic recovery pending manual review.

For the pool pump and water heaters, a clear grid condition alone isn't enough. Before requesting a restart, the rules also check that the local lockout is clear, that all four device protection flags are clear and that the relay is off. A device with a local fault can remain isolated while other loads recover.

### What if a command fails or a reading goes stale?

I keep inverter commands in one place. Emergency restrictions take priority over scheduled charging. A separate check reads back the operating mode after about 40 seconds. An overnight charging request can get a second check at 120 seconds because actual power may take longer to ramp up. A newer mode change cancels the obsolete check.

The meter watchdog checks for frozen readings independently of the charger loop. Repeated notifications can be muted for 30 minutes without suppressing the protective actions. I also monitor charger and inverter fault indications separately from the household import limit.

These are the rules in my saved configuration. The screenshot is a simulation, and I haven't tested a live overload for this post. The thresholds are specific to my setup. Software load management doesn't replace electrical protection.

## 7. Did charging overnight actually save money?

![Battery savings and energy reconciliation](energy-05.png)

*Demo — the model estimates €12.40 in battery savings over 30 days. The home meter shows 301 kWh of grid imports against 300 kWh billed.*

I check the kWh before looking at euros. I match the billing dates and local time zone, net imports and exports within each hour, then compare each tariff period and check exports separately. In this example the whole discrepancy is off-peak, with 151 kWh at home versus 150 kWh billed. I also check whether a correction based on earlier bills has already been applied.

Then I ask two different questions.

- **What was the battery worth?** I compare the same load and solar production with and without storage. I account for the export credit I gave up and the change in stored energy between midnights. Otherwise I could make a day look cheap by ending it with an empty battery.
- **Was the chosen target useful?** I replay the day with the battery still installed. Over 20 demo workdays the chosen targets cost €1.80 less than skipping overnight charging, €0.60 less than a fixed 70% target and €2.10 less than a fixed 100% target. These comparisons overlap, so I never add them to the battery savings.

I use battery energy counters where available. For older gaps I estimate energy from changes in SoC and adjust for losses. I flag those estimates and use complete local days, including 23- and 25-hour days. Even with perfect meters, the alternative bill is always an estimate.

### A quick check on the value of solar charging

Suppose I can buy off-peak energy for €0.12/kWh and export for €0.05/kWh. Using 10 kWh of surplus directly in a car would displace €1.20 of off-peak purchases, but I'd give up €0.50 of export income. The advantage in this simplified example is €0.70. Routing that energy through the home battery first changes the result because of losses.

I use the same principle when reviewing the overnight plan. I keep what I knew at decision time separate from what actually happened. Replaying a day with observed PV and demand tells me how different targets would have performed under those conditions. It doesn't tell me that I could have predicted the best one at 04:00.

## 8. What I've learned

The most useful distinction for me is between deciding how much energy I'd like to buy overnight and deciding how much power I can draw right now. A forecast can help with the first question. For the second, I need fresh readings and a way to respond if a load appears unexpectedly.

The other lesson has been to check the recovery sequence as carefully as the initial response. If everything comes back at once, I can end up right where I started.

## 9. What I'd like to improve

I'd like to incorporate EV departure times and required charge levels without counting historical charging twice. I'm also interested in assessing battery wear and tracking forecast errors by weather source.

## 10. How do you manage this in your own setup?

How do you handle an EV that starts charging after you've picked the overnight battery target? Do you rerun the plan or leave the target alone and let the live power limits decide how much charging actually happens?

Do you allow your home battery to discharge while charging a car? And if you have a three-phase supply, how do you decide which loads to reduce first and when to restore them?

I'd love to hear what's worked for you. Thanks for reading!
