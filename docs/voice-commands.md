# Voice commands
<!-- agent-hint
covers: every intent, the colour and brightness rules, the animations, and examples by language
source: __init__.py:EnclosureControlSkill, locale/
generated: no
verify: python3 docs/check_examples.py
see: bus-messages.md
-->

This page lists what you can say and what the skill does.

## Commands

| Intent | You say | Result | It answers |
| :--- | :--- | :--- | :--- |
| `look_right.intent` | "look right" | eyes look right | "looking right" |
| `look_left.intent` | "look left" | eyes look left | "looking left" |
| `look_up.intent` | "look up" | eyes look up | "looking up" |
| `look_down.intent` | "look down" | eyes look down | "looking down" |
| `look_up_down.intent` | "look up and down" | looping animation | "up and down, up and down" |
| `look_left_right.intent` | "look left and right" | looping animation | "left and right, left and right" |
| `blink.intent` | "blink" | both eyes blink, 10 blink messages | "so this is what it feels like having low F P S" |
| `spin.intent` | "please spin your eyes" | eyes spin | "around the world, here i go" |
| `narrow_eyes.intent` | "narrow your eyes" | eyes narrow and turn red | "this is my evil face" |
| `crazy_eyes.intent` | "crazy eyes" | random looping animation | "artificial intelligence performing artificial stupidity, you don't see this every day" |
| `smile.intent` | "can you smile" | the mouth shows a smile | "i don't know how to smile" |
| `listen.intent` | "do the listening animation" | the mouth shows the listening animation | "when i do this i feel like I'm dancing" |
| `think.intent` | "do the thinking animation" | the mouth shows the thinking animation | "i love thinking" |
| `reset.intent` | "reset your mark 1" | eyes and mouth reset | "this was fun" |
| `eye_color.intent` | "make your eyes red" | red eyes | "Would you like to make this your default eye color?" |
| `custom_eye_color.intent` | "set a custom eye color" | asks for three values | "My brain is wired to understand colors in R G B." |
| `brightness.intent` | "make your eyes brighter" | asks for a value | "What brightness level or percentage would you like?" |

To blink one eye, say "blink the left eye" or "blink the right eye".

The answers from "looking right" to "this was fun" are English text in the code. The skill speaks them in English for every language. The colour and brightness answers come from the `.dialog` files of your language. A `.dialog` file with more than one line gives one line at random.

## Eye colour

Say "set your eye color to green".

1. The skill asks "Would you like to make this your default eye color?"
2. The skill sets the colour.
3. The skill says "Cool. Check out my eyes." or another line of `set_color_success.dialog`.

"Yes" saves the colour as `default_eye_color`. Any other answer, or silence, sets the colour and keeps the saved default.

- **Colour names.** [ovos-color-parser](https://github.com/OpenVoiceOS/ovos-color-parser) reads them in the language of your request.
- **No colour.** After "change the eye color", the skill asks for one, for example "What color would you like my eyes to be?"
- **Unknown name.** The skill says "I don't know that color.  If you know the R G B values you can say 'set a custom eye color'." or "That's not a color I'm familiar with."
- **"default".** This word is not a colour name. "set your eye color to default" does not bring back the saved colour. Say "reset your mark 1". The issue is [ovos-skill-mark1-ctrl#109](https://github.com/OpenVoiceOS/ovos-skill-mark1-ctrl/issues/109).

## Custom eye colour

Say "set a custom eye color". The skill asks for the red, green and blue values, one at a time. It then asks the default colour question and sets the colour.

Answer each question with a whole number from 0 to 255 in digits. The check reads the text as an integer, so a number word such as "fifty" fails. The skill then says "I need a number between 0 and 255" or "The value has to be between 0 and 255". After silence or "cancel", the skill stops and changes nothing.

## Brightness

The eyes have levels from 0 to 30.

| You say | Level | It answers |
| :--- | :--- | :--- |
| "set the eye brightness to 100 percent" | 30 | "Okay, setting brightness to 100%." |
| "set the eye brightness to 75 percent" | 22 | "Okay, setting brightness to 73%." |
| "set the eye brightness to 50 percent" | 15 | "Okay, setting brightness to 50%." |
| "set the eye brightness to 20 percent" | 6 | "Okay, setting brightness to 20%." |
| "set the eye brightness to 50" | 15 | "Okay, setting brightness to 50%." |
| "set the eye brightness to 20" | 19 | "Okay, setting brightness to 63%." |

The skill reads the value in this way:

- With "%" or a word of `percent.voc`, the number is a percentage. The level is the percentage times 30, divided by 100, rounded down.
- Without a percent word, a number below 30 is a level. The skill converts it to a percentage and back, and rounds down each time. A number that is not a multiple of 3 gives one level less: 20 gives level 19.
- Without a percent word, a number from 30 to 100 is a percentage.
- Number words work in the language of your request, for example "fifty".

The skill rejects a value above 100 and a value with no number. It then says "I only understand things like, 'full' or 50%" or "Sorry, I don't understand that brightness.". Words such as "full", "half", "dim" or "auto" are not numbers. The skill rejects them, although one error line suggests "full". The issue is [ovos-skill-mark1-ctrl#108](https://github.com/OpenVoiceOS/ovos-skill-mark1-ctrl/issues/108).

A sentence with no value, such as "make your eyes brighter" or "you're too bright", makes the skill ask for one. There is no relative step. The skill does not save the brightness.

## Animations

Three commands start a loop that runs until you stop it:

- **Look up and down.** The eyes look down after 2 seconds and up after 4 seconds. Each move repeats every 6 seconds.
- **Look left and right.** The same times, with left and then right.
- **Crazy eyes.** Ten random frames, one second apart. Each frame repeats every 3 seconds.

While a loop runs, the mouth does not move with speech. When the loop ends, the skill resets the eyes and the mouth.

- **One loop at a time.** A second loop command speaks its answer but starts nothing.
- **Reset.** The reset command does not end a loop.
- **Stop.** The skill's `stop()` method ends a loop. The skill has no `can_stop()` method, so it does not answer the stop poll of ovos-core. When another active skill says that it can stop, that skill gets the stop command. A global stop, such as "stop everything", reaches every skill.

**Defect in crazy eyes.** Each frame is one of 16 actions. The frames that spin, narrow, turn on or turn off the eyes raise a `TypeError`, and the animation thread stops. Most sets of ten frames hold one of these. After this, no loop starts until you restart the skill. The mouth stays still until a stop command. The colour frames send a malformed colour message, and the blink frames send no side. The issue is [ovos-skill-mark1-ctrl#107](https://github.com/OpenVoiceOS/ovos-skill-mark1-ctrl/issues/107).

## Languages

`ls locale` in the repository lists the languages. The sentences for each intent are in `locale/<language>/<intent>`.

| Language | Look left | Spin | Reset |
| :--- | :--- | :--- | :--- |
| pt-PT | "por favor olha para a esquerda" | "faz a animação de rodopio" | "reinicia a tua cara" |
| pt-BR | "por favor olhe para a esquerda" | "faça a animação de rodopio" | "reinicie a sua cara" |
| es-CO | "por favor mira a la izquierda" | "haz la animación de giro" | "reinicia tu cara" |
| fr-FR | "regarde sur ta gauche" | "lance l'animation de rotation" | "réinitialise ton visage" |
| it-IT | "per favore guarda a sinistra" | "avvia l'animazione della rotazione" | "reimposta la tua faccia" |
| de-DE | "bitte schau nach links" | "starte die Dreh-Animation" | "setz dein Gesicht zurück" |
| nl-NL | "kijk alsjeblieft naar links" | "start de draaianimatie" | "zet je gezicht terug" |
| da-DK | "kig venligst til venstre" | "start snurreanimationen" | "nulstil dit ansigt" |
| kab | "wali ɣer uzelmaḍ" | "sezzuzer allen ma ulac aɣilif" | "err udem-ik ɣer wammud" |
| hi-IN | not supported | | |
| bn-IN | not supported | | |
| mwr | not supported | | |

---
[Home](index.md) · [Next →](bus-messages.md)
