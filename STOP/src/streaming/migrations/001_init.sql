-- 001_init.sql — TimescaleDB schema for detection events
CREATE EXTENSION IF NOT EXISTS timescaledb;

CREATE TABLE IF NOT EXISTS detection_events (
    time        TIMESTAMPTZ     NOT NULL,
    camera_id   TEXT            NOT NULL,
    track_id    INTEGER         NOT NULL,
    class       TEXT            NOT NULL,
    confidence  DOUBLE PRECISION NOT NULL,
    bbox_x1     DOUBLE PRECISION,
    bbox_y1     DOUBLE PRECISION,
    bbox_x2     DOUBLE PRECISION,
    bbox_y2     DOUBLE PRECISION,
    latency_ms  DOUBLE PRECISION
);

-- Convert to TimescaleDB hypertable partitioned by time
SELECT create_hypertable('detection_events', 'time', if_not_exists => TRUE);

-- Index for fast camera + time queries
CREATE INDEX IF NOT EXISTS idx_camera_time ON detection_events (camera_id, time DESC);
