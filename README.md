# minty
I got tired of opening a browser tab to mint a UUID or a throwaway password, so minty does it locally: pick a type, set a length, press Generate, and copy the batch.

## What comes out

There are four kinds of output, chosen from the Type menu.

**Password.** Built with Python's `secrets` module, which draws from the operating system's secure random source. You pick the length (4 to 128) and the character sets: lowercase, uppercase, digits and symbols. Every ticked set is guaranteed to appear at least once, so a password never fails a site's "must contain a digit" rule by bad luck. There is also a switch that removes look-alike characters such as O and 0, or l and 1, which helps when a password will be read aloud or typed from paper.

**UUID v4.** Random, 122 bits, written in the usual hyphenated form.

**UUID v1.** Built from the clock and this computer's network address. It is handy for sortable-ish identifiers, but it leaks both, so minty labels it as not secret.

**Short ID.** Lowercase letters and digits with the look-alikes left out, 8 characters by default. These are for things like invite codes or filenames, and they ignore the character set boxes.

The Batch box makes up to 200 at a time, one per line.

## Picking a length

A rough guide, using the full letters-and-digits alphabet of 62 characters, where each character adds almost 6 bits:

| Length | Bits (approx.) | Good for |
| --- | --- | --- |
| 8 | 48 | low-value accounts that lock out repeated guesses |
| 12 | 71 | most everyday logins |
| 16 | 95 | anything important, and the default here |
| 24 | 143 | keys and tokens stored in a password manager |

Adding symbols raises each character to roughly 6.4 bits, so symbols help less than extra length does. If a site limits the length, tick every set; if it limits the symbols, leave them off and add a few characters.

## Using batches

The batch box is useful for seeding test data. Generate fifty UUID v4 values, copy them, and paste them into a spreadsheet or a fixture file. For one-time invite codes, set Short ID, length 8, batch 100, and hand out a line each. Collisions among 8-character codes are possible in very large batches, so check for duplicates when you need uniqueness. UUID values in a batch are independent of each other and are essentially never repeated.

## About the entropy number

Under the output you will see a figure like "102.6 bits per item (very strong)". For passwords and short IDs it is the length multiplied by the base-two logarithm of the alphabet size, which is what an attacker who knows your settings would have to search through. Two caveats:

- Forcing at least one character from each set removes a small number of possibilities, so the true figure is a touch lower than shown. For passwords over about ten characters the gap is negligible.
- The labels come from simple thresholds: below 28 bits is very weak, below 36 weak, below 60 fair, below 80 strong, and above that very strong. They describe guessing resistance against offline attacks only, and say nothing about whether a site stores your password safely.

## Run it

minty wants Python 3.8+ plus Tk. On Debian-family Linux, install the missing piece with `sudo apt install python3-tk`.

```
python3 app.py
```

Or fetch `minty.pyz` from the Releases page and run it with `python3 minty.pyz`.

## Shortcuts

- Ctrl+G generates a new batch.
- Ctrl+C copies the whole batch, unless you have highlighted part of the output, in which case it copies just that.

## Privacy

Nothing is sent anywhere, and nothing is written to disk. Passwords exist only in the text area until you close the window or generate again. The clipboard is not cleared automatically, so paste somewhere safe and consider clearing it yourself. minty does not create the config folder with any contents, even though the helper function exists for later settings.

## Things to know

- The text area is a normal Tk widget. Anything you can see can be selected, and it may be captured by screen recording tools.
- Symbols are limited to `!@#$%^&*()-_=+[]{};:,.?`, chosen because most sites accept them. Some sites reject a few of these, so shorten the set by retrying if a form complains.
- UUID v1 uses whatever the platform's `uuid` module offers. On systems without a hardware address it may use a random node number instead.
- There are no passphrase lists. Word-based passphrases are a good idea and are on the roadmap.
- Lengths and batch sizes outside the allowed range are adjusted silently to the nearest valid value.

## Why a password has to be at least as long as the number of sets

If you tick all four sets and ask for a length of 3, there is no way to include one of each, so minty tells you to lengthen it rather than breaking the promise.

## How it is organised

All the generation logic sits in a few plain functions at the top of the file, with no window involved. `generate()` takes the type, the counts and the character options and returns the strings along with the entropy figure, so you can import it from another script if you ever need the same behaviour without the interface. The window class only reads the form, calls that function and paints the result.

## Roadmap

- Word-based passphrases.
- Save and recall preferred settings.
- Clear the clipboard after thirty seconds.
- ULID and NanoID styles.
- Export a batch to a file.

## License

MIT.
