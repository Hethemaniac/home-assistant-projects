# Overnight targets and the nine-day replay

[Project index](README.md) · [Original post](https://community.home-assistant.io/t/1037372/28) · 2026-12-28

Thanks `@xaxix`! The total import limit with optional per-phase limits sounds like a good fit here. I’m particularly glad you’re accounting for the battery’s own draw before recalculating the available headroom.

You asked how my optimiser compares with “Recommend only”. I don’t have that head-to-head result yet, but I do have a small winter test that surprised me. **Over nine complete weekdays, charging to 100% every night would have cost €1.05 less than following my optimiser.**

### How I choose an overnight target

Here in Mallorca I can buy cheap electricity overnight. My 19.35 kWh BYD is connected to a three-phase Fronius GEN24, with additional PV from a Deye inverter. Every working day I have to decide how much cheap energy to buy while leaving room for tomorrow’s solar production. If I buy too much, I may end up exporting solar at a much lower price.

My Python job tests ten morning state-of-charge targets, from 10% to 100% in 10-point steps. It starts with the current charge, an hourly demand profile from recent working days and a PV forecast calibrated against past production. For each target I simulate three solar scenarios:

| PV output relative to forecast | Weight |
|---|---:|
| 60% | 25% |
| 100% | 50% |
| 140% | 25% |

I price imports by time of day, credit exports, account for battery losses and value usable energy left at midnight at the off-peak rate. I take the highest target within €0.015 of the lowest weighted daily cost. That buys a little extra cover for a cloudy morning when the price difference is tiny.

From 00:05 to 04:05, an optional top-up can take the BYD to the lower of 50% or the selected target, provided the Wattpilot is online, idle and has no car connected. That check only covers the Wattpilot. From 04:05 to 08:00, I aim for the selected target with a 4.5 kW battery charging cap and a separate 7 kW grid import budget. I also hold back discharge from 14:00 to 18:00 for the evening peak. Home Assistant handles real-time power limits and load shedding separately.

### Why the Vevor can appear to start charging

Both cars (a Mercedes EQE and EQA) have their own Home Assistant integrations, and either car can use either charger. I can measure and adjust the Wattpilot directly. For the single-phase Vevor on L1, I monitor an estimate and use alerts:

`Vevor kW = max(0, EQE kW + EQA kW − measured Wattpilot kW)`

If the Wattpilot drops from 3.6 to 2.4 kW under a cloud while the car still reports 3.6 kW, that creates a phantom 1.2 kW on the Vevor. That’s well above your 200 W trigger. My dashboard filters these mismatches, but I still want to validate the HA sensor before feeding it to your planner.

Would it make sense to let users associate vehicle telemetry with a charging session independently of the physical wallbox? In my case, the car can supply the SoC even when the wallbox has no usable API.

### What the portal tells me

I built a web portal to check the decisions against recorded energy flows and reconcile my cost calculations with electricity bills. Here are two English summary views using actual historical data.

![Estimated solar and battery savings over 30 days](overnight-01.png)

*28 November to 27 December 2026. I used 720 hourly records to compare grid-only supply, PV alone and PV with the BYD, keeping demand and tariffs the same.*

The estimated €187.65 breaks down into €147.17 from PV alone and another €40.48 from adding the battery. This includes taxes and capped export compensation. It’s an estimate of operating savings before equipment costs and depreciation. The €40.48 covers the battery’s whole contribution, including stored solar, so I can’t attribute it all to the overnight optimiser.

### What did the overnight decisions themselves save?

![BYD overnight charging strategy comparison](overnight-02.png)

*Nine complete weekdays between 11 and 24 December 2026. Each alternative starts each day at the same recorded SoC and uses the same actual PV generation and household demand.*

In that replay my selected targets saved €8.53 against skipping overnight grid charging and €0.97 against a fixed 70% target. Fixed 90% and 100% targets were cheaper by €0.62 and €1.05 respectively. That’s a short winter sample, and each day resets to the recorded starting SoC. I’m curious to see how the ranking changes when there’s more solar available.

My month-long shadow test is running on an enhanced version of my own optimiser. Once the EV input is reliable, I’d like to log your “Recommend only” targets alongside mine and replay both on the same days. I’ll share the results, including the days a simple fixed target wins.

Would you consider adding a retrospective comparison like this to the planner? I’d also be interested in how you’d value the energy left in the battery at the end of the comparison period.

Best regards,  
Sebastián
