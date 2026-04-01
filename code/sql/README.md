# 🟧 data-security-and-privacy SQL alert definitions

This directory contains Databricks SQL alert definitions in JSON format for the data-security-and-privacy project.

## 🟦 Alerts

### 🟩 `alerts/serverless_egress_denied_last_day.dbalert.json`

Monitors the `system.access.outbound_network` table for serverless compute outbound network events that have been denied (DROP or DRY_RUN_DENIAL) within the last 24 hours. The alert runs twice daily (07:00 and 15:00 Europe/London) and triggers when any denied events are found, notifying on both alert and OK states.
