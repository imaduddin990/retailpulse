# Chaos checks

`product_catalog_broken.csv` stops before bronze loading with a required-header error. Add `?malformed=true` to either mock API endpoint to exercise retries and unchanged checkpoints. Negative values and nulls are quarantined and excluded from staging.
