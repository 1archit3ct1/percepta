# Autonomous Video Intelligence — Dashboard UI

## Slide 1: Full Dashboard View

**Design Direction:** A surveillance/video analytics dashboard with a warm linen (#F0EAE2) background and dark charcoal (#2A2420) camera tiles. All wireframe silhouettes are rendered in terracotta/copper (#C47A5A) outline style — sophisticated, detailed illustrations (not stick figures). Typography uses IBM Plex Mono for data and Inter for UI labels. The aesthetic is quietly luxurious — 2026 minimalist with warm nude/terracotta tones.

**Layout (left to right):**

**Top Bar:** "VIDEO INTELLIGENCE" in uppercase monospace on the left. Right side shows "2026-03-30 14:32:45" then a green-dot badge "GPU ACTIVE" and an orange-dot badge "4 STREAMS" — both in bordered pill badges.

**Left Sidebar (170px, linen background, separated by thin border):**
- CAMERAS section: Overview, Camera Grid (active — terracotta text with left accent border), PTZ Controls, Heatmaps, Recordings
- EVENTS section: Live Feed, Search, Log, Reporting, Exports
- ANALYTICS section: Dashboard, Models, Rules, Integrations
- ALERTS section: Notifications, Thresholds, Contacts
- SETTINGS section: System, User, Network, License, About

**Center — Active Feeds (2×2 camera grid):**
Four dark charcoal tiles with thin terracotta-tinted top border, each labeled "CAM 01" through "CAM 04" in monospace.

- CAM 01: A walking person silhouette (detailed — visible clothing outline, natural walking pose, hair) labeled "TRACK ID: 2345 - PERSON" in a terracotta label badge. Next to them, a sedan/hatchback car (detailed — visible door lines, windows, mirrors, wheel wells, realistic proportions) labeled "TRACK ID: 2346 - VEHICLE". Both have terracotta bounding boxes.
- CAM 02: A bus (detailed — multiple windows, door, wheels with detail) labeled "TRACK ID: 2348 - BUS" in upper right. A cyclist on a bicycle (detailed — spoked wheels, frame, rider with helmet in cycling posture) labeled "TRACK ID: 2347 - CYCLIST" in center-left. Both with terracotta bounding boxes.
- CAM 03: A person silhouette (detailed — slightly different pose, visible body contour) labeled "TRACK ID: 2349 - PERSON". Below them, a handbag/tote bag (detailed — handle, body, buckle/clasp detail) labeled "TRACK ID: 2350 - BAG". Both with terracotta bounding boxes.
- CAM 04: An SUV/crossover vehicle (detailed — roof rails, larger wheel arches, realistic shape) labeled "TRACK ID: 2351 - VEHICLE". To the right, a person standing (detailed — natural standing pose, visible clothing outline) labeled "TRACK ID: 2352 - PERSON". Both with terracotta bounding boxes.

**Right — Live Events table (300px):**
Title "LIVE EVENTS" in bold uppercase. Below is a scrolling table with columns: timestamp (monospace, muted), camera ID (monospace, terracotta), event type (uppercase), confidence % (green). Rows:
- 14:32:43 | CAM 01 | PERSON DETECTED | 99.8%
- 14:32:41 | CAM 04 | VEHICLE DETECTED | 97.5%
- 14:32:39 | CAM 02 | BUS DETECTED | 98.9%
- 14:32:38 | CAM 01 | PERSON DETECTED | 99.8%
- 14:32:35 | CAM 01 | VEHICLE DETECTED | 99.9%
- 14:32:48 | CAM 04 | VEHICLE DETECTED | 97.5%
- 14:32:47 | CAM 01 | PERSON DETECTED | 99.8%
- 14:32:46 | CAM 04 | PERSON DETECTED | 97.5%
- 14:32:35 | CAM 04 | VEHICLE DETECTED | 97.5%
- 14:32:39 | CAM 02 | BUS DETECTED | 98.9%
- 14:32:37 | CAM 02 | BUS DETECTED | 98.9%

**Far Right — Stats Cards (260px, stacked vertically):**
Four large stat cards with centered content:
1. "4" (huge number) / "ACTIVE CAMERAS" / "Streams currently processing"
2. "1,247" (huge number) / "EVENTS TODAY" / "Total detections since 00:00"
3. "99.2ms" (huge number) / "INFERENCE LATENCY" / "Average model processing time"
4. "94.7%" (huge number) / "DETECTION CONFIDENCE" / "Mean score across all events"

**Bottom Status Bar:** Full width, thin. Left: "AUTONOMOUS VIDEO INTELLIGENCE" in monospace. Right: "~ FPS: 59.9" then gear icon "GPU UTIL: 78%" then sparkle icon "KAFKA LAG: 2ms"
