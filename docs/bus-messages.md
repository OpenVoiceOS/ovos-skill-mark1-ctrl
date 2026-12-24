# Bus messages
<!-- agent-hint
covers: the bus messages the skill sends to the faceplate and the two events it listens for
source: __init__.py:EnclosureControlSkill
generated: no
verify: python3 docs/check_examples.py
see: voice-commands.md
-->

This page is for a developer of a faceplate plugin or of the skill. The skill moves no hardware itself. It calls `self.enclosure`, and a plugin such as [ovos-PHAL-plugin-mk1](https://github.com/OpenVoiceOS/ovos-PHAL-plugin-mk1) acts on the messages.

## Messages the skill sends

`self.enclosure` is the `EnclosureAPI` of [ovos-gui-api-client](https://github.com/OpenVoiceOS/ovos-gui-api-client), which gives each method its message type.

| Method | Message | Data |
| :--- | :--- | :--- |
| `eyes_look` | `enclosure.eyes.look` | `side`: `r`, `l`, `u` or `d` |
| `eyes_blink` | `enclosure.eyes.blink` | `side`: `r`, `l` or `b` |
| `eyes_color` | `enclosure.eyes.color` | `r`, `g`, `b` |
| `eyes_brightness` | `enclosure.eyes.level` | `level`: 0 to 30 |
| `eyes_spin` | `enclosure.eyes.spin` | none |
| `eyes_narrow` | `enclosure.eyes.narrow` | none |
| `eyes_on` | `enclosure.eyes.on` | none |
| `eyes_off` | `enclosure.eyes.off` | none |
| `eyes_reset` | `enclosure.eyes.reset` | none |
| `mouth_reset` | `enclosure.mouth.reset` | none |
| `mouth_smile` | `enclosure.mouth.smile` | none |
| `mouth_listen` | `enclosure.mouth.listen` | none |
| `mouth_think` | `enclosure.mouth.think` | none |
| `activate_mouth_events` | `enclosure.mouth.events.activate` | none |
| `deactivate_mouth_events` | `enclosure.mouth.events.deactivate` | none |

A custom colour sends `r`, `g` and `b` as strings, because the answers are text. The crazy eyes animation has a [defect](voice-commands.md#animations) in its colour, blink, spin, narrow, on and off frames. The skill calls `eyes_on` and `eyes_off` only in that animation, and each call fails before it sends a message. A plugin never receives `enclosure.eyes.on` or `enclosure.eyes.off` from this skill.

## Events the skill listens for

| Event | What the skill does |
| :--- | :--- |
| `mycroft.ready` | sets the saved `default_eye_color`, without speech |
| `mycroft.eyes.default` | sets the saved `default_eye_color`, without speech |

Without a saved colour, the skill does nothing for these events.

---
[← Prev](voice-commands.md) · [Home](index.md)
