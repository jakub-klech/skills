---
name: home-assistant-changes
description: "Change the configuration of a running Home Assistant (automations, helpers, scripts, integrations, a new device in an existing pattern): read state, back up, keep a log, edit through the API in a browser tab, test, roll back."
metadata:
  version: 2.0.0
---

# Changes in Home Assistant

Use this when Claude itself changes the Home Assistant (HA) configuration. Do not use it for instructions that a person carries out, or for questions about current state only.

## 1. Start

1. Notes about the installation, if there are any: naming conventions, helpers, earlier changes.
2. "Do it the same way as for X": first find automation X and copy its pattern, do not design from scratch.
3. Live state: the HA connector (`GetLiveContext`) or `h.states` in the tab (section 2). Do not guess entities: every `entity_id` in the new configuration comes from a read in this session.

## 2. Access

- The Home Assistant MCP server gives state and intents (turn on, turn off, temperature). It cannot change configuration.
- Change configuration in a browser tab where the user is signed in to HA with an administrator account (Claude in Chrome, the installation address, for example `http://homeassistant.local:8123`). Never type the password. A separate administrator account for Claude is best: changes then show up in the history under its name.
- In the HA tab, through the tool that runs JavaScript, wait about 2 s after loading, then `const h=document.querySelector('home-assistant').hass;`
  - read an automation: `await h.callApi('GET','config/automation/config/<id>')`
  - save: modify the object, `delete cfg.id`, `await h.callApi('POST','config/automation/config/<id>',cfg)`, wait 1.5 s
  - enable and run: `h.callService('automation','turn_on'|'trigger',{entity_id})`
  - result of a run: `h.callWS({type:'trace/list',domain:'automation',item_id:'<id>'})`, last trace: `state`, `error`, `script_execution`
- One JS call is one logical operation with a read-back. Confirm a save with another GET or with the entity state.
- This is the internal API of the HA frontend and may change between versions. If a call returns an error, do not try blindly: check the HA version and suggest making the change in the UI.

## 3. Order of work

1. A plan in your answer: what, on which entities, how to undo it. Adding an entity to an existing pattern at the user's request is done right away. Things new to the system (integration, add-on, exposing an entity to an assistant or to the outside) wait for a decision.
2. An HA backup before the change. Write down its time.
3. A log entry BEFORE the change: plan, entities, how to undo. The log can be a file, `ha-log.md`.
4. The change through the API. The automation's `description` says what it does, the helper convention, and refers to the log. That way the next device can be added without searching.
5. Verification: a run or a dry test (for example a threshold changed temporarily, nothing sent), a trace without errors, entity state. What cannot be checked without a physical action (wetting a sensor, opening a window) is a task for the user with the expected result.
6. Exposure of new entities: `h.callWS({type:'homeassistant/expose_entity/list'})`. With automatic exposure on, a new entity may be controllable by the assistant right away. List in the report every controllable entity the user did not ask to expose. Do not change exposure yourself.
7. A log entry AFTER the change: as measured, only what you read back.

Take times in the log from the HA clock or the trace, not from an estimate.

## 4. Pitfalls

- Zigbee2MQTT: an entity becomes `unavailable` only with `availability` enabled. Without it, automations such as "unavailable for 30 min" never fire.
- Cloud integrations (for example Tuya): unavailability may mean a cloud outage, not a device failure.
- Devices with `assumed_state` do not report the real state: only observation confirms it.
- Radiator valves with their own schedule in `auto` mode usually need `heat` before HA can control them.
- When an integration does something natively (for example window detection in a thermostat), do not duplicate it with an automation.

## 5. Notifications

Copy a new notification action from an existing automation of the same urgency, with a repeat guard (an `input_datetime` or `input_text` helper). An alert that breaks through silent mode is only for events that need an immediate reaction (water leak, smoke), with the user's consent.

## 6. Limits

- Never write tokens or passwords in chat, the log or automation descriptions.
- Do not test locks, gates, alarms or heating by actually running them without consent.

## 7. Report

1. What works and since when (one sentence per automation, entity names in `code`).
2. What you checked and at what time, and what is only inferred.
3. Undo: steps or the backup with its time.
4. Tests on the user's side as a checklist.
