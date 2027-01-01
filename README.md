# My Home Assistant projects

I use Home Assistant across three homes. These are my notes on deciding when to charge a battery, when a camera event deserves another notification and how to keep track of the network behind it all.

![Illustrated overview of the three-home setup](architecture-01.jpeg)

## January 2027 update

[What changed in the lab](january-lab.md) covers two EV deadlines, phase limits, PV forecast calibration, Spanish billing regressions and my read-only Hemanlab MCP demo. Try the [overnight simulator](https://github.com/Hethemaniac/ha-solar-battery-lab) or run [synthetic diagnostics](diagnostics.py) locally.

## Start with a project

| Project | Read the article | Try the code |
| --- | --- | --- |
| Hemanlab MCP and diagnostic case review | [Walkthrough](january-lab.md) | [Local server](mcp_demo.py) · [Client check](check_mcp.py) |
| Three homes, wall tablets, robots and change review | [Architecture](architecture.md) · [Community](https://community.home-assistant.io/t/1041284) | [Read-only monitoring notes](mini-soc.md) · [Alert grouping](availability_demo.py) |
| PV forecasts, BYD storage, two EVs and three phases | [Energy management](energy.md) · [Community](https://community.home-assistant.io/t/1041406) | [Solar & Battery Lab](https://github.com/Hethemaniac/ha-solar-battery-lab) |
| 33 cameras, incident grouping and local AI captions | [Frigate](frigate.md) · [Community](https://community.home-assistant.io/t/1041423) | [Incident replay](incident_demo.py) |

## Run the two small examples

Download the ZIP from the **Code** menu and extract it. Run these commands in the extracted folder with Python 3.10 or later. Both examples work offline using only the standard library.

```sh
python3 incident_demo.py
python3 availability_demo.py
```

The first example turns six synthetic observations into three camera alerts, preserving incident state across a simulated restart. The second ignores a single missed check and groups two sustained outages into one alert. Both are simplified teaching examples. They never connect to a camera, router, notification service or Home Assistant. For the larger energy demo, follow the instructions in the [companion repository](https://github.com/Hethemaniac/ha-solar-battery-lab#readme).

## Follow the experiments

- [Forecast calibration, weather station plans and the code release](solar-notes.md)
- [Separating EV charging from household demand](load-forecast.md) using [HA Energy Forecast](https://github.com/m-zenker/ha-energy-forecast)
- [Monitoring and energy control](follow-ups.md)
- My contributions to the [Smart Battery Planner discussion](https://community.home-assistant.io/t/1037372) cover [simultaneous charging and phase limits](planner-notes.md), [a nine-day winter replay](overnight.md) and [time-of-use prices, battery wear and demand uncertainty](tariffs.md).

## About this collection

The original articles and replies cover the period through 28 December 2026. The January update documents subsequent experiments. Each entry links to the original message so you can read the full conversation and any later corrections. The other participants' comments stay on the forum. The third-party projects linked here belong to their respective authors.

The illustrations include mock-ups and synthetic data. The economic follow-ups identify estimates derived from historical measurements separately. The examples describe one installation and omit private configuration, credentials, live camera feeds and equipment controls.

I use AI tools for development, analysis and help writing in English. Questions, corrections and reproducible examples are welcome in the original threads. Please leave private information out of public discussions.
