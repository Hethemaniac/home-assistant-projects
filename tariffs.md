# Tariffs, wear and forecast uncertainty

[Project index](README.md) · [Original post](https://community.home-assistant.io/t/1037372/30) · 2026-12-28

Hi `@xaxix`!

Thank you for such a detailed and constructive response.

I've already started incorporating several of your suggestions into my shadow-mode simulator, and I have some interesting preliminary results to share.

### My electricity tariff

I realised that I hadn't provided my actual electricity prices, which are quite important for understanding the economic decisions behind my optimiser.

I'm based in Mallorca, Spain, and my electricity tariff has three different pricing periods.

These are the effective variable electricity prices used by my optimiser, including electricity taxes and VAT.

| Period | Working-day hours | Price per kWh |
|---|---|---:|
| Off-peak | 00:00–08:00 | €0.1399 |
| Standard | 08:00–10:00, 14:00–18:00 and 22:00–00:00 | €0.1844 |
| Peak | 10:00–14:00 and 18:00–22:00 | €0.2773 |

Weekends and applicable tariff holidays are off-peak throughout the day.

The effective solar export value used in my simulation is approximately €0.0763/kWh.

As you can see, peak electricity is almost twice the price of overnight electricity.

This is why I actively charge my stationary battery from the grid overnight and try to preserve stored energy for the most expensive periods.

For example, between 14:00 and 18:00 on working days, my system restricts battery discharge to preserve energy for the evening peak starting at 18:00.

Your observation about the asymmetric economic consequences of undercharging and overcharging during winter makes a lot of sense in my situation.

### Battery degradation — you made a very good point!

To answer your question, my original comparison did account for charging and discharging losses, but it didn't include a separate battery degradation cost.

I've now repeated the original nine-day comparison using your suggested assumption of €0.02 per kWh delivered by the battery.

Here are the results:

| Metric | Result |
|---|---:|
| Original advantage of charging to 100% | €1.05 |
| Additional battery discharge with the 100% strategy | 21.09 kWh |
| Estimated additional degradation cost | €0.42 |
| Remaining advantage of charging to 100% | €0.63 |

Your suggestion reduced the apparent advantage of the fixed 100% strategy by approximately 40%.

The fixed strategy still wins over this particular winter sample, although the difference is now very small.

Of course, the degradation cost remains an assumption. I'd be interested in how you determine an appropriate degradation cost for different battery technologies and installations.

### Household consumption uncertainty

I've also implemented your suggestion regarding consumption uncertainty.

Previously, my optimiser evaluated three different solar production scenarios while keeping household demand constant.

The new experimental model combines those three solar scenarios with two demand scenarios.

| Household demand scenario | Weight |
|---|---:|
| Expected consumption | 75% |
| 25% higher household and HVAC consumption | 25% |

This gives me six combinations for every battery target evaluated.

EV charging demand is handled separately to avoid artificially increasing it along with household consumption.

The initial weights are experimental, and I intend to validate them against historical forecasting errors.

### Valuing the remaining battery energy

I've also added an alternative approach inspired by your explanation.

The experimental optimiser estimates which future consumption could be covered by the remaining battery energy, prioritising the most expensive hours.

It then averages the estimated replacement value with the lowest available electricity price and applies an additional €0.02/kWh safety margin.

For retrospective comparisons, I'm keeping both the conservative off-peak valuation and an alternative valuation based on average electricity prices.

I'm particularly interested in seeing how much the chosen valuation method influences the recommended charging target.

### EV charging and the Vevor

I've incorporated a ten-minute rolling minimum filter for the estimated Vevor charging power into the experimental model.

I'll be monitoring whether this eliminates the phantom charging events without introducing an excessive delay when a genuine charging session begins.

I've also added support for reading vehicle SoC independently of the charger and calculating remaining charging requirements when an explicit target is available.

### Comparing our optimisers

Thank you for clarifying how the Balance tab behaves in Recommend only mode. That's an important distinction.

I've prepared my monitoring system to record the recommended action and target SoC from your planner separately, once the corresponding sensors are available.

All these changes are running exclusively in shadow mode. My production battery controller and electrical protection automations remain unchanged.

I'm keeping the original simulation running alongside the new experimental version so that I can evaluate the impact of these changes independently.

I think one of the most interesting aspects of this experiment will be discovering which improvements actually translate into meaningful financial savings.

Once we have a larger sample, I'll share the results.

I'm also planning to incorporate measurements from a local weather station to investigate whether local solar radiation data can improve our intraday forecasts.

Thanks again for the exchange of ideas. I've already learned several useful things from this discussion, and it's great to be able to test them against a real installation.

Best regards,  
Sebastián
