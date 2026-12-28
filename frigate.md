# Frigate incidents and local captions

[Project index](README.md) · [Original post](https://community.home-assistant.io/t/1041423/1) · 2026-12-27

[Run the offline incident example](incident_demo.py)

Hi everyone!

Imagine someone walks up to a gate carrying a parcel. One camera picks them up, loses track of them for a moment and gives them a new event ID. A second camera sees them a few seconds later.

How many times should my phone buzz?

That question shaped my Frigate setup more than the choice of AI model did. I want the first useful picture straight away. I want a second angle if it tells me something new. And if the computer running my vision model is offline, I still want the picture.

I have **33 cameras configured in Frigate**. A smaller group feeds a perimeter alarm that I manage through Home Assistant. I wrote a Python service to decide which events belong together, send alerts and keep track of what I've already seen.

## What arrives on my phone

![A simulated person alert before and after the caption update](frigate-01.jpeg)

*Offline illustration of the same photo message at two points in time. The scene, confidence score and example caption are synthetic. I used a mock messaging service and a sample model response.*

When an event qualifies, the service requests a Frigate snapshot with a bounding box. It sends the photo to Telegram with the camera label, time, detection confidence and a link to the clip. As soon as Telegram returns the message ID, a background worker can ask a local Qwen vision model to describe the image.

If a description comes back, the worker edits the caption of that same message. I can glance at the picture immediately and check the extra context later without having to match a second message to the first one.

There are two details I'd keep even if I changed models tomorrow.

- **The model has no vote on whether I get the initial alert.** A slow response or a timeout can't hold up the photo. If the snapshot itself fails, the service tries a text alert.
- **The caption is a hint.** “A person in a yellow jacket carrying a parcel” is useful. Whether I was expecting a delivery is a different question. I don't use the description to identify the person or decide that an event is harmless.

For privacy, I've used offline illustrations and test results throughout this post. I haven't included live footage, real camera names or a map of the installation.

## How the pieces fit together

![Diagram of Frigate detection, Home Assistant state and asynchronous photo enrichment](frigate-02.png)

*The Python service reads Frigate events, keeps the incident state and synchronises with Home Assistant. The caption update is a separate step.*

Here's the division of work in my setup.

| Component | What I use it for |
|---|---|
| Frigate | Object detection, event IDs, snapshots, recordings and clips |
| Intel GPU with OpenVINO | Running the object detector |
| Home Assistant | Alarm mode, incident status and persistent notifications |
| Python service | Filtering events, grouping incidents, reminders and recovery |
| Local Qwen model | Optional descriptions of selected snapshots |
| Telegram | Delivering the photo and updating its caption |

For this particular alarm I read Frigate's HTTP events API directly. The service polls for recent person events and also asks for events still in progress. That second query matters. Someone could still be in the frame even though the start of their event has fallen outside the recent-events window.

I merge the two sets by event ID and process them in time order. Home Assistant and the service exchange alarm state, so I can see what the alarm is doing without opening the NVR.

One privacy distinction is worth spelling out. **Detection and image analysis run locally.** Sending a photo through Telegram still sends it outside my network. Anyone building a strictly local system would need to choose a different delivery channel.

## Why I keep an incident separate from a Frigate event

A Frigate event ID is useful for tracking an object within a camera view. It doesn't tell me how many notifications I want about a situation.

I filter for person detections on the cameras I've selected, exclude events marked as false positives and check confidence and duration. For some views I also check how much of the frame the detection occupies. A rule that works well for a close-up can discard a perfectly good detection in a longer view.

After those checks, I keep two bits of information for different reasons.

1. **Event IDs already seen.** If the same event turns up in both API queries, I process it once. Seeing it still in progress can keep the incident active.
2. **Cameras that have already sent an alert during this incident.** If tracking restarts on the same camera, a new ID alone doesn't earn another photo. A different camera can contribute a new angle.

I ran the actual incident logic locally with six synthetic observations. Here's the result.

![Offline replay showing six observations and three camera alerts](frigate-03.png)

*Camera A reports the same event twice, then a different ID. Camera B adds a new angle. After a simulated restart, A is still recognised as already reported and C can contribute a new view.*

The distinction between **pausing reminders** and **ignoring new information** is deliberate. If I've already seen a picture, I may want the reminders to stop. I still want to know if another camera picks up activity. The replay checks that this distinction survives a restart.

There is a trade-off here. Two unrelated people appearing close together can end up in the same incident. This is time-based grouping across selected cameras. It doesn't establish that the person in one frame is the person in another. I'd be interested in how others handle that ambiguity.

## What happens when something breaks?

A few failure cases have influenced the design.

- **Home Assistant becomes unavailable.** The service keeps its own incident state on disk and reconciles it with HA when the connection returns. It needs to distinguish an old state from a more recent manual change.
- **The vision computer is busy or offline.** The original photo remains available. The worker backs off after an error and caches successful descriptions by event ID to avoid analysing the same image repeatedly.
- **A camera stops delivering frames.** I check camera activity and the events API separately. An empty list of detections is only reassuring if the system is actually able to detect things.
- **The clip isn't ready yet.** The snapshot can arrive before the recording is available. I also learned that asking for a high-quality JPEG won't recover detail that was missing from the detection stream.

## Running 33 cameras on Frigate

One troubleshooting lesson was to separate three different workloads when looking at GPU and CPU usage.

**Decoding video**, **running object detection** and **recording the original stream** have different costs. In the configurations where I have two streams available, I can use a smaller one for detection and keep the main stream for recording.

On my Intel setup I ran into intermittent `Failed to sync surface` errors when VAAPI decoding and OpenVINO inference shared the GPU. The configuration I settled on uses CPU decoding, OpenVINO on the Intel GPU for detection and stream copy for recording.

That choice costs CPU time. I'd be particularly interested in hearing from anyone who has run both workloads reliably on the same Intel GPU over longer periods. Which measurements helped you distinguish a decoder issue from an inference bottleneck?

## An unexpected use for Frigate: which EV is on which charger?

I also use Frigate in a separate part of my [Home Assistant energy project](https://community.home-assistant.io/t/1041406). We have two EVs and two chargers. When both cars are plugged in, knowing that both are charging doesn't necessarily tell me which car is on the Wattpilot.

I compare two signals. One comes from local image matching on a Frigate frame. The other comes from comparing vehicle connection timestamps with the charger's connection event. If the timestamps are too close to distinguish the cars, the timing check can return no match.

![Five combinations of vehicle image matching and charging timestamps](frigate-04.png)

*Offline test of the actual decision function with five synthetic input pairs. This checks how matches are combined, not the accuracy of the camera model.*

If only one signal gives a usable answer, the dashboard can use it. If both point to different cars, I leave the assignment unconfirmed. Before saving a result, the service also checks that it's still looking at the same charging session.

The result is an informational label in Home Assistant. It doesn't start or stop either charger. I'd much rather see “unconfirmed” than a convincing charging history attached to the wrong car.

## How I test changes

![Local test run with examples of the behaviours checked](frigate-05.png)

*All 27 automated tests in the alarm suite passed in this run. The table shows a selection. The tests use simulated events and mocked external services.*

The test I find most useful deliberately interrupts an incident. It sends events from different cameras, pauses reminders, restores the saved state in a new instance and feeds it more events. That catches mistakes I'd probably miss if I only tested a single person walking past one camera.

I also check that the photo is submitted before the vision worker starts, that a caption update targets the original message and that a failed snapshot triggers the text fallback.

These tests tell me how the software handles the inputs I give it. They can't tell me how often a real camera misses a person, how accurate an AI caption is or how quickly a message reaches a phone.

## How do you handle this in your setup?

The question I'm most interested in is the one I started with. **When two cameras see activity a few seconds apart, what makes the second view worth another notification?**

I'd love to hear whether you group events by camera, by zone, by time or by something else entirely. And if you've tried local vision models, which details in the captions have actually helped you decide whether to open the clip?

Thanks for reading!
