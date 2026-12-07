-- Target Week 2 Apache Cassandra CQL Schema (Query-Driven Event-Log Design)
-- Replication: NetworkTopologyStrategy across 3 Availability Zones (dc1 = 3)
-- Satisfies AP1 (idempotent high-write append), AP2 (latest N events per stream-day),
-- AP3 (time-range slice within stream-day), and AP4 (point lookup by stream-day + timestamp + event_id).

CREATE KEYSPACE IF NOT EXISTS eventlog
WITH replication = {
    'class': 'NetworkTopologyStrategy',
    'dc1': 3
}
AND durable_writes = true;

CREATE TABLE IF NOT EXISTS eventlog.events_by_stream_day (
    tenant_id      text,
    stream_id      text,
    event_date     date,
    event_time     timestamp,
    event_id       timeuuid,
    event_type     text,
    source_host    text,
    severity       text,
    payload_bytes  int,
    payload        text,
    checksum       text,
    schema_version int,
    PRIMARY KEY ((tenant_id, stream_id, event_date), event_time, event_id)
) WITH CLUSTERING ORDER BY (event_time DESC, event_id DESC)
  AND compaction = {
      'class': 'org.apache.cassandra.db.compaction.TimeWindowCompactionStrategy',
      'compaction_window_unit': 'DAYS',
      'compaction_window_size': '1'
  }
  AND gc_grace_seconds = 86400
  AND comment = 'Bounded daily stream partitions for high-write event-log benchmark (Week 2-4)';
