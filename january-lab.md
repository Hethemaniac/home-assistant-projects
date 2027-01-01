# What changed in my Home Assistant lab

1 January 2027 · [Project index](README.md) · [Solar and Battery Lab](https://github.com/Hethemaniac/ha-solar-battery-lab)

## Can both cars leave early?

I used to check whether the home battery reached its target. That hid a fairly obvious problem. I could meet the target by leaving one of the cars short. I now keep three separate energy balances and count time above the whole-home and individual phase thresholds.

The new [overnight replay](https://github.com/Hethemaniac/ha-solar-battery-lab/blob/main/night_lab.py) starts with two EV requests and a battery target, then adds a household load partway through. Try moving either departure forward. A fixed strategy holds back 300 W of grid capacity. The flexible strategy can use part of that when demand is stable and the deadline is tight. Both keep the phase buffer in the calculation. The clock advances by a minute, but inputs are five-minute averages. An unseen spike or a delayed response still matters.

My private dashboard now compares complete nights within a rolling 90-day window. That is a retention setting. The number of valid observations depends on actual coverage. A reconstructed EV request uses hindsight. I keep it separate from a request captured before planning. The public examples use fictional data throughout.

## What I learned from other HA projects

- **Smart Battery Planner.** With xaxix I tested two cases where a charger could have room on one phase but too little across the home, or the reverse. The updated automation example combines both limits. I replayed eight template checks offline. The fallback to 6 A still matters when a reading goes missing. My separate pause tests try 60, 120 and 300 seconds of stable margin. I have not verified automatic restarts on a live charger. [Forum discussion](https://community.home-assistant.io/t/1037372/57)
- **Utility Tariffs and PowerCompare.** Kevin fixed a Spanish export-credit issue involving a price revision inside a bill. The five synthetic export checks and four separate contracted-power checks now pass here on library 0.26.1. The engine can use distinct inputs for peak and off-peak kW. The checks do not test the settings screen. [Release notes](https://github.com/macuistin/ha-utility-tariffs/releases/tag/v1.12.1) · [Reproduce the checks](https://github.com/Hethemaniac/ha-solar-battery-lab#optional-billing-checks)
- **Battery costs.** I track unpriced opening energy separately. I also compare spreading a completed cycle's cost over its measured output with using modelled losses. Battery wear and potential export revenue are separate estimates. I do not add them to a supplier invoice.
- **HA Energy Forecast.** I compare household demand without EV charging against earlier profiles, including a 28-day window. The [forecast demo](https://github.com/Hethemaniac/ha-solar-battery-lab/blob/main/forecast_lab.py) also scores PV calibration by inverter on matching days. The local LightGBM setup is separate. [Forecast notes](load-forecast.md)
- **AION EMS Zeus.** I compare EV-first, battery-first and flexible solar allocation on the same eligible hours. Energy deferred in one hour can still be needed later. [Original discussion](https://community.home-assistant.io/t/1041284/3)

My private lab uses an authorised daily tariff cache. This repository contains no tariff database, service credentials, guest links or household telemetry.

## Hemanlab MCP · a local diagnostic example

I want an assistant to tell me when a reading deserves investigation and how much evidence it has. The public [diagnostics](diagnostics.py) use synthetic inputs. They require Python 3.10+ and Europe/Madrid time zone data. Some result labels are in Spanish.

```sh
python3 -B diagnostics.py
python3 -B -m unittest
```

- **Phase loading.** One interval is missing on purpose. The report counts 287 of 288 samples and finds one interval above the illustrative threshold. It estimates the charger and balanced battery contributions.
- **Battery.** An idle battery near reserve can coincide with grid imports. The output lists possible explanations. The inverter's internal decision is unknown.
- **Weekly demand.** The last closed day is compared with the median of complete days. Missing observations stay missing. A large deviation prompts review.
- **Case review.** [The SQLite example](case_log.py) groups repeat observations by day and category and keeps the first evidence. The demo reviews one case as inconclusive in a temporary directory, removed after the run. Review is outside the MCP interface.

### Try the optional MCP server

In a fresh Python 3.14 environment, install the SDK and run the local client check.

```sh
python -m pip install mcp==1.30.0
python -B check_mcp.py
```

The [check](check_mcp.py) starts a stdio subprocess, lists the tools and calls all three. For a desktop client choose the environment's Python executable and pass `-B` and the absolute path to [mcp_demo.py](mcp_demo.py) as separate arguments. The tools take no arguments and return synthetic results. They have no Home Assistant connection, device controls or network listener. The client may send its conversation to a model provider. Keep personal data out of examples and issues.
