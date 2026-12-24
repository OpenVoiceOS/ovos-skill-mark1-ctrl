# Mark 1 Enclosure Control
<!-- agent-hint
covers: what the Mark 1 skill does, how to install it, what to say to it, and its two settings
source: __init__.py, locale/en-US/, pyproject.toml
generated: no
verify: python3 docs/check_examples.py
see: docs/index.md
-->

This [OpenVoiceOS](https://github.com/OpenVoiceOS) skill controls the faceplate of a Mycroft Mark 1 by voice. It changes the eye colour and brightness, moves the eyes, and shows mouth animations.

## Install

```bash
uv pip install --prerelease=allow ovos-skill-mark1-ctrl ovos-PHAL-plugin-mk1
```

Run it in the environment that runs OpenVoiceOS, then restart OpenVoiceOS. The stable release of the skill is older than these pages, so `--prerelease=allow` is necessary.

The skill needs:

- **A Mycroft Mark 1.** At load, the skill looks for one with [ovos-i2c-detection](https://github.com/OpenVoiceOS/ovos-i2c-detection). The detection uses the `i2cdetect` command (package `i2c-tools`) and reads the faceplate board on `/dev/ttyAMA0`. When it finds no Mark 1, the skill raises an error and does not load.
- **[ovos-PHAL-plugin-mk1](https://github.com/OpenVoiceOS/ovos-PHAL-plugin-mk1).** The skill only sends bus messages. The plugin moves the faceplate.

The skill needs no network.

## What to say

| You say | Result | It answers |
| :--- | :--- | :--- |
| "set your eye color to green" | green eyes | "Would you like to make this your default eye color?", then "Cool. Check out my eyes." |
| "set a custom eye color" | asks for red, green and blue values | "My brain is wired to understand colors in R G B." |
| "set the eye brightness to 50 percent" | brightness at 50 % | "Okay, setting brightness to 50%." |
| "look up" | eyes look up | "looking up" |
| "look left and right" | eyes move until you stop them | "left and right, left and right" |
| "blink the left eye" | the left eye blinks | "so this is what it feels like having low F P S" |
| "narrow your eyes" | narrow red eyes | "this is my evil face" |
| "reset your mark 1" | eyes and mouth reset | "this was fun" |

The skill has more than one wording for the colour and brightness answers, and picks one at random.

Sentences in other languages work too: "por favor olha para a esquerda" (pt-PT), "regarde sur ta gauche" (fr-FR), "bitte schau nach links" (de-DE). The answers to movement and mouth commands are English in every language.

The "crazy eyes" animation has a defect that can block every looping animation until a restart. [Animations](docs/voice-commands.md#animations) explains it.

## Settings

| Key | Default | Effect |
| :--- | :--- | :--- |
| `default_eye_color` | not set | A list `[r, g, b]`. The skill sets this colour when it receives `mycroft.ready` or `mycroft.eyes.default`, and on the reset command. It saves the key when you answer "yes" to the default colour question. |
| `current_eye_color` | not set | The skill saves the colour that a colour command sets, and also a restored default colour. It does not save the red of "narrow your eyes" or the colours of "crazy eyes". It does not read this key. |

By default, the settings file is `~/.config/mycroft/skills/ovos-skill-mark1-ctrl.openvoiceos/settings.json`.

## Documentation

| Page | What you get there |
| :--- | :--- |
| [Voice commands](docs/voice-commands.md) | every intent, the colour and brightness rules, the animations and the languages |
| [Bus messages](docs/bus-messages.md) | what the skill sends to the faceplate and what it listens for |
| [Mark 1 hardware](https://openvoiceos.github.io/beta-technical-manual/mark1/) | the faceplate and the enclosure API, in the technical manual |

## Credits

JarbasAI, and Mycroft AI ([Mark 1](https://github.com/MycroftAI/mycroft-mark-1)).

## License

`pyproject.toml` declares Apache-2.0. The [LICENSE](LICENSE) file holds the MIT license text, copyright 2018 Matthew Scholefield.
