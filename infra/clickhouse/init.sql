CREATE TABLE IF NOT EXISTS vitals_metrics
(
    event_time   DateTime64(3),
    patient_id   String,
    vital_type   String,
    value        Float64,
    unit         Nullable(String),
    llm_status   String,
    raw_payload  String,
    ingested_at  DateTime64(3) DEFAULT now64(3)
)
ENGINE = MergeTree
PARTITION BY toDate(event_time)
ORDER BY (patient_id, event_time, vital_type);

CREATE VIEW IF NOT EXISTS vitals_latest AS
SELECT
    patient_id,
    vital_type,
    argMax(value, event_time) AS latest_value,
    max(event_time) AS latest_event_time,
    max(llm_status) AS llm_status
FROM vitals_metrics
GROUP BY patient_id, vital_type;
