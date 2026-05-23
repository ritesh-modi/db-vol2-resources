# DEPLOY WITH: chmod +x <this file> && ./<this file>    # requires DATABRICKS_HOST/TOKEN env vars
#
# Chapter 40, Listing 40.5 - Publish, set permissions, schedule.
#
# Extracted from the chapter generator script.

# Publish via the UI:
#   Draft > Publish (one click)
#   Version history now shows v1.0.0 as the Published version.
#
# Or publish via the CLI (returns immediately once the published version
# is registered):
#
#   databricks lakeview publish <dashboard-id> --warehouse-id <warehouse-id>

# Set permissions. The dashboards object accepts CAN_READ (view-only),
# CAN_RUN (view + re-run queries), CAN_EDIT (modify), and CAN_MANAGE
# (full control including permissions). The CLI permissions command
# group is generic and takes the full access_control_list body as JSON.
databricks permissions set dashboards <dashboard-id> --json '{
  "access_control_list": [
    {"group_name": "retail-leadership",       "permission_level": "CAN_READ"},
    {"group_name": "retail-analysts",         "permission_level": "CAN_RUN"},
    {"group_name": "retail-dashboards-team",  "permission_level": "CAN_EDIT"}
  ]
}'

# Create a Monday schedule. cron_schedule, warehouse_id, and pause_status
# all go inside the JSON body. The CLI exposes only --display-name,
# --warehouse-id, --pause-status, and --json on lakeview create-schedule;
# everything else lives in the body.
SCHEDULE_ID=$(databricks lakeview create-schedule <dashboard-id> --json '{
  "display_name": "Weekly Exec Summary",
  "cron_schedule": {"quartz_cron_expression": "0 0 6 ? * MON", "timezone_id": "Europe/London"},
  "warehouse_id": "<warehouse-id>",
  "pause_status": "UNPAUSED"
}' --output json | python3 -c 'import sys,json; print(json.load(sys.stdin)["schedule_id"])')

# Attach the CEO as a subscriber. One create-subscription call per
# recipient. user_id is the workspace user_id (integer).
databricks lakeview create-subscription <dashboard-id> "$SCHEDULE_ID" --json '{
  "subscriber": {"user_subscriber": {"user_id": "<ceo-user-id>"}}
}'

# Verify: at 06:00 Monday, the dashboard refreshes against the warehouse
# and the subscriber receives an email containing a link to the
# refreshed snapshot. Outbound PDF, page selection, and run-as
# service-principal settings are configured separately through the
# Subscription destination (notification-destination IDs) and through
# dashboard-level "run as" settings in the workspace UI, not through
# create-schedule flags.
