JOB_SCHEMA = (
    """CREATE TABLE jobs(
id TEXT PRIMARY KEY,project_id TEXT NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
revision_id TEXT NOT NULL REFERENCES revisions(id) ON DELETE CASCADE,
type TEXT NOT NULL, request_key TEXT NOT NULL, params_json TEXT NOT NULL DEFAULT '{}',
status TEXT NOT NULL, stage TEXT, done INTEGER,total INTEGER,attempt INTEGER NOT NULL,
retry_of TEXT REFERENCES jobs(id),error_json TEXT,created_at TEXT NOT NULL,
started_at TEXT, finished_at TEXT,artifact_id TEXT)""",
    """CREATE UNIQUE INDEX active_request ON jobs(request_key)
WHERE status IN ('queued','running','validating','cancelling')""",
    """CREATE TABLE job_events(job_id TEXT REFERENCES jobs(id) ON DELETE CASCADE,
seq INTEGER,type TEXT,data_json TEXT,created_at TEXT,PRIMARY KEY(job_id,seq))""",
    """CREATE TABLE artifacts(id TEXT PRIMARY KEY,
project_id TEXT NOT NULL REFERENCES projects(id) ON DELETE CASCADE,
revision_id TEXT NOT NULL REFERENCES revisions(id) ON DELETE CASCADE,
job_id TEXT NOT NULL REFERENCES jobs(id) ON DELETE CASCADE,type TEXT NOT NULL,
size_bytes INTEGER NOT NULL,sha256 TEXT NOT NULL,tools_json TEXT NOT NULL,
summary_json TEXT NOT NULL,created_at TEXT NOT NULL)""",
)
