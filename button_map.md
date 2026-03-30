# Button Map — Autonomous Video Intelligence (Repo 06)

Every interactive element in the UI, its component type, and its wired API route.

---

## Sidebar Navigation

| Label | Type | Component | API Route / Action |
|-------|------|-----------|-------------------|
| Overview | Nav Link | `<SidebarLink>` | `GET /api/v1/cameras/overview` |
| Camera Grid | Nav Link (active) | `<SidebarLink active>` | `GET /api/v1/cameras/grid` |
| PTZ Controls | Nav Link | `<SidebarLink>` | `GET /api/v1/cameras/ptz` |
| Heatmaps | Nav Link | `<SidebarLink>` | `GET /api/v1/analytics/heatmaps` |
| Recordings | Nav Link | `<SidebarLink>` | `GET /api/v1/recordings` |
| Live Feed | Nav Link | `<SidebarLink>` | `WS /ws/events/live` |
| Search | Nav Link | `<SidebarLink>` | `GET /api/v1/events/search` |
| Log | Nav Link | `<SidebarLink>` | `GET /api/v1/events/log` |
| Reporting | Nav Link | `<SidebarLink>` | `GET /api/v1/reports` |
| Exports | Nav Link | `<SidebarLink>` | `POST /api/v1/exports` |
| Dashboard | Nav Link | `<SidebarLink>` | `GET /api/v1/analytics/dashboard` |
| Models | Nav Link | `<SidebarLink>` | `GET /api/v1/models` |
| Rules | Nav Link | `<SidebarLink>` | `GET /api/v1/rules` |
| Integrations | Nav Link | `<SidebarLink>` | `GET /api/v1/integrations` |
| Notifications | Nav Link | `<SidebarLink>` | `GET /api/v1/alerts/notifications` |
| Thresholds | Nav Link | `<SidebarLink>` | `GET /api/v1/alerts/thresholds` |
| Contacts | Nav Link | `<SidebarLink>` | `GET /api/v1/alerts/contacts` |
| System | Nav Link | `<SidebarLink>` | `GET /api/v1/settings/system` |
| User | Nav Link | `<SidebarLink>` | `GET /api/v1/settings/user` |
| Network | Nav Link | `<SidebarLink>` | `GET /api/v1/settings/network` |
| License | Nav Link | `<SidebarLink>` | `GET /api/v1/settings/license` |
| About | Nav Link | `<SidebarLink>` | `GET /api/v1/settings/about` |

---

## Top Bar Controls

| Label | Type | Component | API Route / Action |
|-------|------|-----------|-------------------|
| GPU ACTIVE badge | Status Badge | `<StatusBadge type="gpu">` | `GET /api/v1/system/gpu-status` (polled every 2s) |
| 4 STREAMS badge | Status Badge | `<StatusBadge type="streams">` | `GET /api/v1/streams/count` (polled every 5s) |
| Date/Time display | Live Clock | `<LiveClock>` | Client-side — no API |

---

## Camera Grid

| Label | Type | Component | API Route / Action |
|-------|------|-----------|-------------------|
| 2×2 grid toggle | Toggle Button | `<GridToggle value="2x2">` | Client-side layout state |
| 3×2 grid toggle | Toggle Button | `<GridToggle value="3x2">` | Client-side layout state |
| Add Camera | Primary Button | `<Button variant="primary">` | `POST /api/v1/cameras` |
| CAM 01 tile | Clickable Tile | `<CameraTile id="cam-01">` | `GET /api/v1/cameras/cam-01/stream` → opens full-screen |
| CAM 02 tile | Clickable Tile | `<CameraTile id="cam-02">` | `GET /api/v1/cameras/cam-02/stream` |
| CAM 03 tile | Clickable Tile | `<CameraTile id="cam-03">` | `GET /api/v1/cameras/cam-03/stream` |
| CAM 04 tile | Clickable Tile | `<CameraTile id="cam-04">` | `GET /api/v1/cameras/cam-04/stream` |
| Detection bounding box | Hover Tooltip | `<DetectionBox trackId>` | `GET /api/v1/tracks/{trackId}` on hover |
| Track ID label | Clickable Label | `<TrackLabel trackId>` | `GET /api/v1/tracks/{trackId}/history` |

---

## Live Events Panel

| Label | Type | Component | API Route / Action |
|-------|------|-----------|-------------------|
| Events list | Live Stream | `<EventsFeed>` | `WS /ws/events/live` (push) |
| Event row | Clickable Row | `<EventRow eventId>` | `GET /api/v1/events/{eventId}` |
| Confidence % | Display | `<ConfidenceBadge>` | Derived from WebSocket payload |

---

## Stats Cards

| Label | Type | Component | API Route / Action |
|-------|------|-----------|-------------------|
| Active Cameras count | Live Counter | `<StatCard metric="active_cameras">` | `GET /api/v1/streams/count` |
| Events Today count | Live Counter | `<StatCard metric="events_today">` | `GET /api/v1/events/summary?period=today` |
| Inference Latency | Live Metric | `<StatCard metric="inference_latency">` | `GET /api/v1/system/metrics` (polled every 1s) |
| Detection Confidence | Live Metric | `<StatCard metric="detection_confidence">` | `GET /api/v1/analytics/confidence` (polled every 5s) |

---

## Bottom Status Bar

| Label | Type | Component | API Route / Action |
|-------|------|-----------|-------------------|
| FPS counter | Live Metric | `<BottomMetric metric="fps">` | `GET /api/v1/system/metrics` (polled every 1s) |
| GPU UTIL % | Live Metric | `<BottomMetric metric="gpu_util">` | `GET /api/v1/system/gpu-status` (polled every 2s) |
| KAFKA LAG | Live Metric | `<BottomMetric metric="kafka_lag">` | `GET /api/v1/system/kafka-lag` (polled every 2s) |
