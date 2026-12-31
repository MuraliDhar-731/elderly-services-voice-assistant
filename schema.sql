CREATE TABLE IF NOT EXISTS assistant_events (
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    intent TEXT NOT NULL CHECK (intent IN (
      'welcome','timeout','end','handoff','eligibility','privacy','fallback',
      'housing','food','transportation','wellness','insurance','employment',
      'caregiving','protection','legal'
    )),
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);
