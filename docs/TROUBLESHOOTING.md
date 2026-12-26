# Troubleshooting

Use this page before opening an issue. Do not paste passwords, tokens, `.storage` files,
`secrets.yaml`, Home Assistant databases, or unsanitized OK API captures.

## Setup Fails

- Confirm the same email and password work in the OK mobile app.
- Confirm Home Assistant is running a supported version, as listed in the README requirements.
- Check **Settings > System > Logs** for OK integration errors.
- If reauthentication starts, complete it from **Settings > Repairs** or the integration entry.

When opening a setup issue, include:

- OK integration version.
- Home Assistant version.
- Installation method: HACS custom repository, manual copy, or development checkout.
- The setup step where it failed.
- Redacted logs from the same startup or setup attempt.

## Entities Are Unavailable

- Check whether the OK account still has a home charger in the OK app.
- Reload the OK integration entry.
- Use the force refresh button only as a troubleshooting control to verify whether REST-backed data
  can still refresh.
- Check for authentication, connection, or Firestore watcher messages in the logs.

Unavailable entities usually mean one of these conditions:

- Home Assistant has no current OK data after startup.
- The OK app API did not return the charger/session data needed by that entity.
- The charger or connector was removed from the OK account.
- Authentication failed and reauthentication is needed.

## Realtime Updates Are Delayed

Connector and charging status use OK Firestore watches when realtime updates are enabled and the
watcher starts successfully. If Firestore runtime support is missing or misconfigured, Home
Assistant creates a non-fixable repair issue and the integration continues with polling. Transient
watcher failures retry with bounded backoff. If a watcher keeps failing, Home Assistant creates a
warning repair while the integration continues to poll as a fallback.

## How Realtime Updates Work

Realtime updates are used for data that OK publishes through Firestore documents:

- Connector status, such as available, preparing, charging, suspended, or faulted.
- Charging-session status, including the current session state, session power/energy, and schedule
  values when OK publishes them for the active session.

When **Realtime updates** is enabled, the integration starts Firestore document watches for those
sources. Firestore's Python watcher is synchronous, so the integration runs watch setup and cleanup
outside Home Assistant's event loop, then schedules state updates back onto the event loop when OK
pushes a document change.

Polling is still used for data that is not fully covered by those realtime documents:

- Account and charger discovery.
- Charger metadata.
- Current charging sessions and schedule fallback data from the primary v3 endpoint plus the
  optional APK-observed v2 endpoint.
- Energy prices.
- Receipt and last-session data.
- Watcher recovery and HTTP snapshots after startup, retries, or force refresh.

If realtime updates are disabled, connector and charging-session status continue to update through
polling and HTTP snapshots. If realtime updates are enabled but the watcher cannot start, Home
Assistant raises a repair issue and the integration keeps polling instead.

If updates look delayed:

- Confirm **Realtime updates** is enabled in the integration options.
- Inspect the account **Last refresh** diagnostic entity. Its realtime attributes show whether
  watchers are active, disabled, retrying, or unavailable.
- Inspect the charger **Last refresh** diagnostic entity for connector-specific realtime status.
- Check logs for Firestore watcher startup or retry messages.
- Confirm polling still updates the entity after a refresh cycle.
- Avoid repeatedly pressing force refresh; it bypasses freshness windows and can increase API load.
  Do not put it in recurring automations.

## Diagnostic Entities

The account-level **Last refresh** diagnostic entity shows when shared OK API areas last refreshed:

- Account settings.
- Charger overview.
- Energy prices.
- Active sessions.
- Charging receipts.
- Refresh trigger and whether a refresh is in progress.
- Realtime status, active watcher count, retrying watcher count, and whether realtime is
  unavailable.

Each charger also has a disabled-by-default **Last refresh** diagnostic entity for charger-specific
sources:

- Charger status.
- Session status.
- Session receipt.
- Realtime status for that charger's connector watches.

Use these entities to verify whether a problem is limited to realtime updates, polling, schedules,
prices, or receipts before opening an issue.

## Schedule, Stop, Update, Or Cancel Fails

Creating a schedule targets the selected connector and needs a valid start time. The scheduled end
is optional; if an end is supplied, the integration validates that it is after scheduled start. In
normal use, choose a future schedule because OK may reject past schedules. Updating, stopping,
canceling, and editing the schedule datetime entities normally use OK's active schedule token when
one is available. If no token is available, schedule creation/update falls back to connector-based
scheduling. Stopping and canceling still require OK to report an active charging session or schedule
for that connector.

OK may report a schedule with only a start time. In that case, `schedule_from` shows the start,
`schedule_to` is empty, and `schedule_duration` is unavailable until an end time exists.
After a successful schedule command, the integration records the submitted start/end values locally
so Home Assistant can show the requested schedule immediately. OK remains the source of truth:
local command echoes, v3 current-chargings snapshots, v2 current-chargings snapshots, and
charging-session Firestore watcher events are compared by their source/update timestamp. If the
freshest source reports no active schedule for the connector, the schedule datetime entities become
empty again.

- Select the OK connector status sensor for the correct connector.
- Confirm the OK app shows an active charging session or schedule.
- For schedule windows, scheduled end must be after scheduled start.
- Naive datetimes are interpreted in the Home Assistant local timezone.

## Known OK API Behavior

This integration is unofficial and uses OK app APIs, not a public Home Assistant API contract.
OK may change API behavior, rate limits, authentication, Firestore documents, or command responses
without notice.

When reporting a likely OK API behavior change:

- Use the **OK API behavior change** issue template.
- Include the integration version and Home Assistant version.
- Include redacted logs.
- Describe what still works in the OK app.
- Do not include app credentials, device IDs, raw tokens, or unsanitized API payloads.

## Debug Logging

Add temporary logging only while reproducing a problem, then remove it again.

```yaml
logger:
  logs:
    custom_components.ok: debug
```

Restart or reload logging, reproduce the issue, copy only the relevant redacted lines, then turn
debug logging off again.
