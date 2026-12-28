# Forecast calibration

[Project index](README.md) · [Original post](https://community.home-assistant.io/t/1041406/3) · 2026-12-27

Hi V.T.!

Thank you very much for your kind words!

It's fascinating to see how independently we've arrived at such similar solutions, even in terms of dashboard design.

Interestingly, I've also just started running an alternative optimisation model in shadow mode alongside my existing energy management system.

I'm currently comparing three strategies over a one-month period:

- My existing battery optimisation system.
- A new fixed-target optimisation model.
- A dynamically adaptive model that recalculates decisions throughout the day.

I'm also experimenting with independent solar forecasting for each inverter, separating EV charging from historical household consumption and incorporating temperature-dependent electricity demand.

One of my main objectives is to determine whether a more sophisticated forecasting model actually translates into meaningful financial savings.

I'd be particularly interested in learning more about your adaptive solar forecasting model:

- How do you calibrate predictions against actual production?
- Do you combine multiple weather providers?
- How do you handle forecast uncertainty?
- Which metrics do you use to evaluate your shadow model?
- Do you evaluate forecasting accuracy and financial performance separately?

I'd be very happy to exchange experiences and compare our results once we've collected enough data.

Congratulations on making Zeus available as a configurable HACS integration. That's a significant achievement.

I'll definitely take a closer look at your project!

Best regards,
Sebastián

---

# Weather station plans

[Project index](README.md) · [Original post](https://community.home-assistant.io/t/1041406/5) · 2026-12-28

Thanks, V.T.! Your point about two providers agreeing and still getting the day wrong really stuck with me.

I've added daily MAE, RMSE, WAPE and cumulative bias to my shadow comparison. I also log days when two weather sources give similar PV estimates but both miss the measured output in the same direction. Both estimates use the same clear-day reference, so a shared error could come from my conversion model too. I only have one completed day with the individual weather inputs archived so far, so it'll be a while before I can draw any conclusions.

I'm planning to buy an Ecowitt Wittboy GW3001 with the WS90 outdoor sensor. In our Mediterranean island climate, I'd like to see whether changes in the local light readings help explain shortfalls in PV production when the forecasts agree but clouds move in. I'd use it to track relative changes rather than as a calibrated irradiance reference.

Have you tried comparing forecast irradiance with a local solar radiation sensor, especially on days when all three arrays underperform together? I'd be curious how you separate a missed cloud forecast from an error in the model for an individual array.

I'll keep the electricity cost comparison separate, as you suggested. Thanks for sharing the results, including the cases where V2 still wins!

---

# The public code release

[Project index](README.md) · [Original post](https://community.home-assistant.io/t/1041406/9) · 2026-12-28

Hi `@Sir_Goodenough`, thanks for pointing that out! There was no code link in the original post. I’ve now put together a public version you can run locally:

**[Home Assistant Solar & Battery Lab on GitHub](https://github.com/Hethemaniac/ha-solar-battery-lab)**

You can download the ZIP, extract it and run `python3 demo.py` from the extracted folder. Open `dashboard.html` to see the overnight targets and what they would have cost. The demo uses synthetic data, so you can try it without connecting anything to your Home Assistant instance.

I’ve included the Python code I use for forecasting, battery planning, replaying decisions and checking electricity bills. The dashboard is a simplified demo, and the EV and power limit examples are for observation only. I’ve left out the private configuration and the code that sends commands to my equipment.

And yes, I use AI to help with development and to write in English. The setup in the original post is the one I run at home.

Hope you enjoy exploring it! If you try changing the forecast or the tariff, I’d love to hear which charging strategy wins for you.

Sebastián
