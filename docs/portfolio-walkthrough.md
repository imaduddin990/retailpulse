# Portfolio walkthrough: what to look at first

Start with `ingestion/extractors/common.py`. It contains the two properties I
care most about in a batch pipeline: a retry should not duplicate data, and a
bad row should not quietly contaminate the reporting layer.

Then inspect `dbt/models/staging`. Every staging model keeps one current row
per business key using the most recent ingestion time. The marts under
`dbt/models/marts` answer actual retail questions rather than merely mirroring
source tables.

Finally, use the demo script to replay ingestion. The first run lands source
data in bronze; a repeat run produces no additional rows. That is a more useful
demonstration of reliability than a screenshot of a completed DAG.
