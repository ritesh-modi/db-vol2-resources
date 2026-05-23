"""
Chapter 40, Listing 40.2 - Subscriptions managed via the Databricks SDK.

Extracted from the chapter generator script.
Deploy / run inside a Databricks workspace; outside Databricks the
_runtime shim provides local fallbacks so this file still imports.

TIER B: runs end-to-end with Databricks credentials set and the
chapter-level bootstrap executed first (this file runs it).

Prerequisites:
    export DATABRICKS_HOST=https://adb-<workspace-id>.<region>.azuredatabricks.net
    export DATABRICKS_TOKEN=dapi...
    pip install databricks-sdk

NOTE: this listing manipulates a real dashboard. The dashboard must be
PUBLISHED before a schedule can be attached (the Lakeview API rejects
schedules on draft dashboards with a 404 Unable to find published
dashboard error). Replace dashboard_id, warehouse_id, and the subscriber
user_id placeholders with values from your workspace.
"""

from _setup_chapter import bootstrap
bootstrap()  # create catalogs, schemas, and sample tables this chapter uses


# Schedules and subscriptions are two separate Lakeview API calls. The
# schedule defines WHEN the dashboard refreshes and on WHICH warehouse;
# the subscription defines WHO gets notified. One schedule can carry many
# subscriptions (one create_subscription call per recipient).
from databricks.sdk import WorkspaceClient
from databricks.sdk.service.dashboards import (
    Schedule, Subscription, Subscriber, SubscriptionSubscriberUser,
    CronSchedule, SchedulePauseStatus,
)

w = WorkspaceClient()

DASHBOARD_ID = "01ef5678abcdef01"        # the published dashboard
WAREHOUSE_ID = "abcd1234efgh5678"        # warehouse used to refresh the dashboard
CEO_USER_ID  = 1234567890123456          # workspace user_id (integer)

# 1. Create the schedule. cron_schedule + display_name + warehouse_id +
#    pause_status are the only fields the API accepts here. The cron
#    expression follows Quartz syntax (six or seven fields, not five).
schedule = w.lakeview.create_schedule(
    dashboard_id=DASHBOARD_ID,
    schedule=Schedule(
        display_name="Weekly Exec Summary",
        cron_schedule=CronSchedule(
            quartz_cron_expression="0 0 6 ? * MON",   # 06:00 every Monday
            timezone_id="Europe/London",
        ),
        warehouse_id=WAREHOUSE_ID,
        pause_status=SchedulePauseStatus.UNPAUSED,
    ),
)
print(f"Schedule created: {schedule.schedule_id}")

# 2. Attach one subscription per recipient. user_subscriber takes the
#    workspace user_id (integer). For groups or notification destinations
#    swap the Subscriber payload for destination_subscriber.
subscription = w.lakeview.create_subscription(
    dashboard_id=DASHBOARD_ID,
    schedule_id=schedule.schedule_id,
    subscription=Subscription(
        subscriber=Subscriber(
            user_subscriber=SubscriptionSubscriberUser(user_id=CEO_USER_ID),
        ),
    ),
)
print(f"Subscription created: {subscription.subscription_id}")
