select date_trunc('day', quarantined_at)::date health_date, source_name, reason_code, count(*) quarantined_rows from quarantine.records group by 1,2,3
