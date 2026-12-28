# Testing HA Energy Forecast

[Project index](README.md) · [Original post](https://community.home-assistant.io/t/1041406/10) · 2026-12-28

Hi `@mzenker`!

Thank you very much for sharing your project!

I spent some time exploring your repository, and I found your approach particularly interesting because we're independently tackling several of the same problems.

In fact, **I've already incorporated your forecasting engine into my own shadow-mode testing environment!** 😊

### 1. What I've implemented so far

I'm currently running the LightGBM forecasting engine from HA Energy Forecast v0.12.2 locally, alongside my existing household consumption forecasting model.

I've integrated the forecasting core directly into an isolated Python environment rather than deploying the complete AppDaemon application.

The first training run completed successfully using **732 consecutive hours of historical measurements** from my installation.

I'm currently using:

- Historical household electricity consumption.
- Corrected energy flows accounting for photovoltaic production and battery charging and discharging.
- Outdoor temperature measurements and forecasts.
- Independent EV charging measurements and estimates.
- Spanish public holidays.
- Prediction intervals.

For the initial experiment, I'm limiting the weather inputs to outdoor temperature because I don't yet have comparable historical measurements for all the other weather variables.

The model is generating its 48-hour forecast, and I'm retaining the 47 complete future hours for evaluation, excluding the current partially observed hour.

Everything is running in shadow mode, completely isolated from my production automations.

### 2. An interesting finding regarding EV detection

You mentioned that my installation might be a challenging test for EV detection, and you were absolutely right!

I tested your default threshold-based EV detection against my historical consumption data.

Here are some preliminary observations:

| Metric | Result |
|---|---:|
| Historical hours analysed | 732 |
| Hours with combined EV energy above 0.2 kWh | 225 |
| Hours identified using the default 7 kWh threshold | 7 |
| Hours with independently measured Wattpilot energy above 0.2 kWh | 144 |
| Matching hours detected by the default threshold | 6 |

These are hourly observations rather than individual charging sessions.

The combined EV figures include the estimated Vevor consumption, so I've also included the independently measured Wattpilot figures as a more reliable reference.

The reason is probably quite straightforward.

My charging strategy frequently involves relatively low charging power, particularly when dynamically adjusting charging current according to available photovoltaic surplus and household power limits.

For example, the Wattpilot often operates between approximately 1.4 and 3.7 kW in single-phase mode, while the Vevor typically represents an additional load of approximately 1.7 kW.

Consequently, a significant proportion of our charging activity can remain below the default detection threshold.

Fortunately, your implementation already supports sensor-based EV separation through `split_ev_charging_from_sensor()`, which is what I'm currently using for the actual training process.

### 3. Vehicle telemetry and charging infrastructure

Another interesting aspect of my installation is that both vehicles, a Mercedes EQE and a Mercedes EQA, have their own Home Assistant integrations.

Either vehicle can use either charger.

The Fronius Wattpilot provides direct power measurements and dynamic charging current control.

For the Vevor, I rely on vehicle telemetry and calculate its estimated charging power as follows:

```
Vevor power = max(0, EQE charging power
                     + EQA charging power
                     - Wattpilot measured power)
```

One of the challenges is that the vehicle APIs and the Wattpilot operate with different update intervals.

For example, when a cloud passes and the Wattpilot immediately reduces its charging power, the vehicle API may take several minutes to reflect that change.

This can temporarily create phantom charging activity on the Vevor.

I'm currently experimenting with additional filtering mechanisms to minimise these discrepancies.

I think this makes our installation an interesting real-world test case for your forecasting model.

### 4. Comparing our forecasting approaches

My existing experimental model uses up to 35 days of historical data, separates household demand, HVAC consumption and EV charging, and incorporates temperature-dependent consumption.

I'm now collecting predictions from both approaches before the corresponding consumption occurs.

I intend to compare:

- Hourly MAE and RMSE.
- Short-term and longer-term forecast accuracy.
- Prediction interval coverage.
- Performance under changing weather conditions.
- Behaviour during unusual household consumption events.
- The potential economic impact on overnight battery charging decisions.

I'm particularly interested in your prediction intervals because my existing battery optimiser currently evaluates six combinations of solar production and household demand using predefined scenario weights.

#### Solar production scenarios

| Expected solar production | Weight |
|---|---:|
| 60% of forecast | 25% |
| 100% of forecast | 50% |
| 140% of forecast | 25% |

#### Household consumption scenarios

| Expected consumption | Weight |
|---|---:|
| Normal household demand | 75% |
| 25% higher household and HVAC demand | 25% |

EV charging is evaluated separately.

Your model could potentially help replace some of these predefined assumptions with statistically derived uncertainty estimates.

Ultimately, I'd like to determine whether improved consumption forecasting translates into measurable financial savings when optimising the overnight charging of my 19.35 kWh BYD battery.

### 5. Future improvements to our environmental measurements

I'm also working on improving the quality of the environmental data available to both models.

I've recently purchased two Shelly H&T Gen3 sensors to begin independently measuring indoor temperature and humidity.

One of the reasons for doing this is that several of my Mitsubishi air conditioning units have temperature sensors located in suspended ceilings, which may not accurately represent the temperature experienced by people inside the rooms.

For example, during a recent 30-day analysis, I found a median difference of approximately **7.5°C** between the temperature reported by one Mitsubishi unit and a Shelly Wall Display located in the same bedroom.

I still need to establish how much of that discrepancy comes from sensor placement, calibration and potential self-heating.

I'm also planning to install an Ecowitt weather station to collect local outdoor temperature, humidity, rainfall, wind and solar radiation measurements.

Since I'm based in Mallorca, Spain, I'm particularly interested in studying the relationship between local Mediterranean weather conditions, household thermal behaviour and photovoltaic production.

Once these measurements have been validated, I'd like to investigate whether they improve the forecasting accuracy of both systems.

### 6. A question about low-power EV charging

Have you considered an adaptive EV detection mechanism based on household consumption patterns, sustained increases in power and recurring charging signatures?

I appreciate that distinguishing variable-rate EV charging from other large household loads is quite challenging, especially with hourly measurements.

It might be particularly useful for installations that dynamically adjust charging power according to solar surplus.

I'd also be interested in your thoughts on combining vehicle telemetry with statistical EV detection when direct charger measurements are unavailable or unreliable.

### 7. A little transparency about my development workflow

Since AI-assisted development has also come up in this discussion, I'd like to be completely transparent about how I work.

I'm Spanish, and I use AI to help me organise my thoughts, translate my explanations into English and prepare my replies on this forum, including this one.

However, my use of AI goes considerably further than writing and translation.

I use **T3 Code** as my development environment, combining several AI models, including:

- **Anthropic Claude**
- **OpenAI Astra**
- **Google Gemini**
- **Qwen**, running locally on my own infrastructure

I use these models collaboratively for:

- Software development and system architecture.
- Home Assistant automation design.
- Communication protocols and hardware integrations.
- Mathematical modelling and optimisation algorithms.
- Historical data analysis.
- Debugging and troubleshooting.
- Technical documentation.
- Simulation and performance comparisons.
- Independent technical reviews.

I also use different models to cross-review implementations, challenge assumptions and identify potential mistakes before deploying changes.

For critical systems, particularly those involving electrical power management, I use additional validation procedures, simulation environments and human approval before changes reach production.

The experimental integration of your forecasting engine is itself an example of this AI-assisted development workflow.

AI has become an integral part of how I develop and maintain my home automation infrastructure.

The installation, hardware, measurements, experiments and practical challenges are all real. I make the final decisions about what gets implemented in my home and take responsibility for those decisions.

I also believe it's important to acknowledge that AI can make mistakes, which is precisely why I place so much emphasis on independent validation, historical replay and shadow-mode testing.

Personally, I find the combination of human experience, open-source software, community knowledge and multiple AI models incredibly powerful.

I'm very happy to discuss this development methodology as well, should anyone be interested.

### 8. Sharing our work

I've also recently published an offline version of my own project, including the forecasting algorithms, battery optimisation, financial calculations and simulation framework:

**[Home Assistant Solar & Battery Lab — GitHub](https://github.com/Hethemaniac/ha-solar-battery-lab)**

The integration with your forecasting engine is currently running in my private experimental environment.

I'll be very happy to share the comparative results once we've collected enough data, regardless of which approach performs better.

If you have any recommendations regarding the configuration of your model for my particular installation, I'd be delighted to test them.

Thank you again for making your work publicly available.

One of my main motivations for sharing my own projects in this community was to discover what other people were doing, exchange ideas and learn from different approaches.

Your project is a perfect example of why I decided to participate.

I look forward to seeing what we can learn from these experiments together.

Best regards,  
Sebastián
