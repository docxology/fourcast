# DAF ReviewStream 2026

## One two-hour broadcast

When two witnesses agree, how many independent observations do we have? Start with an ant that has lost its way in a Blake poem. End with two identical error messages on a switcher that can mean different things. Ask the audience to vote twice, once before the first chapter and again at the close.

**Choose `review-2026` for the complete single show.** The [agenda](../src/fourcast/static/examples/review-2026.json) has 31 cues. The [December 16 edition](../src/fourcast/year.json) supplies 154 cards. Each work has its own introduction, audience question, credits and source link. The [nine longer episodes](#nine-forkable-agendas) below preserve the earlier December 15 reading list and timings. The separate `review` example is a general-purpose template.

![The offline presenter with a separate audience window, coverage count and host notes](review-2026.png)

### Get to the first card

Run any one of these commands in a checkout after `uv sync --locked`. The default mode uses a simulated switcher. Exports require new filenames.

```sh
uv run --locked fourcast --example review-2026
uv run --locked fourcast --example review-2026 --export-review presenter.html
uv run --locked fourcast --example review-2026 --export-library production.zip
uv run --locked fourcast --example review-2026 --check --at 01:53:00
```

- **At the desk**, choose **Bundles**, search `review-2026` and click **Open presenter deck**. Loading the title separately changes the desk rundown. The deck always contains the packaged edition, even if you edit the rundown.
- **Without the desk**, open `presenter.html` in a desktop browser. It includes its own scripts, typography rules and drawings. Source links require internet access when opened.
- **For the producer**, open `FourCast/review-2026/` in the extracted ZIP. Print `host.html` for spoken prompts or `rehearsal.html` for switcher checks. `reading-list.html` is the audience handout. `stream-title.txt` and `stream-description.txt` are draft copy with planned timestamps. Only `review-2026.json` imports as a v1 agenda. The interactive deck is a separate export.

The [moderator sheet](../src/fourcast/moderator.md) includes a pinned message, the two polls, nine prediction prompts and a correction procedure. It travels with the production ZIP as `moderator.md`.

### Follow the presenter in offline OBS

**Papers** steps through the 130 papers. **Works** includes the 11 companions. **Show** follows all 154 cards, including opening, chapter introductions, intermission and closing. Changing the sequence leaves the picture alone. The next title appears above **Pin card**. Pin a place before taking a question, then use **Return to** to bring it back. The pin lasts for the current tab.

| Control | Result |
| --- | --- |
| J / K | Step forward / back in the selected sequence |
| → / ← | Advance / reverse one timed card in the full show |
| Shift + J | Mark the current work and advance. At the final work, just mark it |
| M | Toggle the current review mark |
| R | Reveal or hide the evidence on a spotlight |
| Space | Start or pause the clock outside form controls |

The standalone deck and **Open presenter deck** stay independent. For a bound offline rehearsal, render a trusted copy of the artwork on the operator machine and use a dedicated 1920×1080 collection. This requires a local Playwright Chromium installation or `CHROMIUM_PATH`. Choose a new directory.

```sh
uv run --with playwright python scripts/render_review.py review-art
uv run --locked fourcast --mode test --example review-2026 --bindings review.fourcast-bindings.json --review-art review-art
```

1. Inspect the 163 PNGs and keep the generated manifest with them. Use a [private binding file](bundles.md) with 31 distinct scene UUIDs in [agenda order](../src/fourcast/static/examples/review-2026.json) and the exact bundle digest. Create one dedicated, visible Image source per scene named `Review card 01` through `Review card 31`. Use each initial PNG printed by the renderer, at native size from the top left. Keep other overlays outside the verification area. Never reuse these image inputs in another show.
2. Select the bound profile and collection. Enable Studio Mode, select Cut or Fade of at most two seconds and check every output is idle in native OBS. Open **Paper desk** from the main toolbar. Opening a tab, searching, filtering and restoring marks issue no switch. **Send once** updates offline Program once. **Link OBS** sends the current card and follows future steps. **Pause link** leaves the current OBS picture in place while you browse.
3. Wait for each confirmation. Within one scene the dedicated input switches files directly, including on Program. Between scenes the bridge checks the target artwork, cues Preview if needed, and triggers the current transition once. The presenter verifies the Program UUID and compares a 640×360 named scene sample, rows 16–319, against the rendered card. Other scalers or overlays can cause a hold. Check the actual Studio Program picture too. This sample cannot prove a separate Studio copy or a viewer feed.
4. **Follow clock** advances every timed card even when the step buttons target papers only. Seek changes reach OBS on release. A hold stops automatic following. Keep the tab foregrounded during timed runs. Opening another desk, moving Preview, disconnecting, or changing an output can invalidate a pending step. Inspect both buses, the artwork and output state before **Check OBS**, then explicitly relink. There is no automatic retry. Reloading always starts unlinked.
5. Rehearse #233 → #196 in the same scene, jump to #249, reveal and hide, then check both sides of intermission. Never capture the operator tab. **Pause link** has no effect on an independently captured audience window. Neither the review key nor Offline test grants output commands. Native OBS controls remain independent.

### Show clock

The nine chapters run twelve minutes each. Use the first minute to pose a question, nine minutes for a survey, and two minutes for a spotlight. Each survey gives 14–16 works 33–39 seconds apiece. Read the hook, offer one example and leave the question visible. Save longer responses for discussion. Each spotlight is a separate work. The clock includes the break.

| Start | Chapter or handoff | Works | Spotlight start and comparison |
| --- | --- | ---: | --- |
| 00:00 | Opening poll | — | Two witnesses who read one report |
| 00:03 | The eye and the hive | 16 | 00:13 · #179 · What counts as an archived work? |
| 00:15 | Attention in motion | 16 | 00:25 · #113 · What did Lean prove? |
| 00:27 | Games of incomplete information | 15 | 00:37 · #249 · Where is the hidden king? |
| 00:39 | The path back to a claim | 17 | 00:49 · #247 · Can you locate a deleted sentence? |
| 00:51 | Agents that can stop | 16 | 01:01 · #206 · Which proposal goes on hold? |
| 01:03 | Intermission | — | Hold for four minutes. Export marks and check the return. |
| 01:07 | Who gets a vote? | 15 | 01:17 · #180 · Who selected the judges? |
| 01:19 | Promises with a clock | 16 | 01:29 · #256 · Which drill met the recovery target? |
| 01:31 | When representations change | 15 | 01:41 · #241 · What changes with the lattice rule? |
| 01:43 | The stream looks back | 15 | 01:53 · #265 · Did the cut happen? |
| 01:55 | Discussion | — | One question from each half and a sourced correction |
| 01:58 | Closing poll | — | Compare votes. Credit collaborators. End at **02:00**. |

### Rehearse the audience view

1. Select **Audience window**. Allow the pop-up for this page if needed. Capture only the picture titled **FourCast · Audience · ReviewStream 2026**. In OBS, check its 16∶9 framing, the smallest source credit and the absence of notes and browser controls. The simulated desk cannot verify your physical capture.
2. Search for `#233`. Select **Light for a lost ant**. The paused clock should jump to 00:04:00. Check both windows. Mark the work using the circle or **M**. Change to **Unreviewed works** and confirm that it disappears from that list. Clear the search and select **All chapters**.
3. Select #249. Invite a prediction about the hidden king before clicking **Reveal comparison**. Confirm both conditions, denominators and the restriction on the opponent. Hide the comparison or move to another card. **Focus notes** makes room for the script on a small monitor.
4. Start the clock. When running, selecting a card or using **←** / **→** keeps elapsed time and turns off **Follow clock**. The slider always seeks. The readout shows early starts or overruns. When paused, a card selection seeks to that card’s planned start. **Follow clock** immediately selects the scheduled card, then advances slides as the clock runs. It starts off.
5. Jump to the final minute. Confirm the clock stops at 02:00:00. The last picture stays up. Starting again at the end rewinds the deck. Check and stop actual outputs separately. Use a fresh tab for the show so rehearsal marks stay separate.

![Audience view after the hidden king prediction, showing 2 versus 19 checkmates across two sets of 30 trials](review-spotlight.png)

### Keep the operator in control

**Every selection, seek or reveal changes the audience window immediately.** A shared capture can already be on Program. Search and filtering are safe for browsing. To inspect another slide privately, use a second copy of the presenter or the printed script. Verify which window is captured after reconnecting. Advancing the desk rundown does not advance the slides. Only the explicitly linked Paper desk can change OBS directly. No presenter controls YouTube.

If you fall behind, keep the clock running. Read the hook and reserve further examples for the spotlight. At the break there are **80 works** behind you and **61** ahead. If you missed one, keep it unmarked and use a question slot to return. At 01:55 check **Unreviewed works**. Avoid claiming complete coverage when the clock reaches the end.

**Export log** at intermission and before closing or refreshing. Marks live in the tab. **Restore marks** merges checked items from a matching log without changing the picture or clock. Check the actual elapsed time before resuming. The exported mark time follows the deck clock, including seeks. Verify chapters against a recording before posting. If the audience window fails, hold a verified standby picture, reopen it and confirm capture and sound before returning.

### Audit the year

The [pinned catalog](https://github.com/docxology/docxology/blob/b469c5f552b21b2ae46273b66446196f9d2e4959/data/works.json) was generated December 16, 2026 at 22:41:56 UTC. Its 2026 rows comprise **130 Paper, 5 Book, 3 Report, 2 Series and 1 Course**. Of 141 records, 137 supply a DOI and four use another source. The Paper label includes software deposits, preprints and related editions. The count measures catalog records. Peer review and independence require separate checks. Rights in linked works remain with their holders.

Before presenting, compare a fresh local copy of the [public catalog](https://danielarifriedman.com/data/works.json) with this edition. Run the following from a checkout.

```sh
uv run --locked python scripts/check_review_year.py /path/to/works.json
```

The [checker](../scripts/check_review_year.py) exits nonzero for added, missing, duplicate or changed 2026 records. A different file hash alone can reflect a new export time or another year. Review late changes against the sources. Update the edition, title, counts, handout, timing, spotlight comparisons and tests together. If an agenda changes, recompute its SHA-256 after reconciling the cards. Only the exact packaged agenda bytes receive `position.reviewCard` from `--check --at`. For an ordinary fork, revise the speaker materials separately.

## Longer episodes from December 15

The first episode asks how attention shifts between insects, a Blake print and a model of perception. The rest of the series moves through learning, games, research tools and public communication. Start with **Bundles**, search `daf-`, then select an episode or click **Fork ZIP** to edit your own copy. To take everything, use **Download library**.

![Run times of eight public agendas with boundaries drawn to scale](manuscript/figures/shows.svg)

## An episode in practice

```sh
fourcast --example daf-01
fourcast --example daf-01 --export-library episode-one.zip
fourcast --check --example daf-01
```

The commands are independent. In rehearsal select **Blakean Entomology** at minute five. Cue Slides and inspect the card. At minute eight select **Fourfold Vision**. Both topics use Slides. Change the actual page separately in production. Keeping the same scene makes this an effective drill for distinguishing the intended topic from the picture.

| Start | Host task | Role |
| --- | --- | --- |
| 00:00 | Introduce the theme and citation keys | Opening |
| 05:00 | Six three-minute reviews | Slides |
| 23:00 | First twelve-minute deep dive | Slides |
| 35:00 | Break and check the next slide | Holding |
| 40:00 | Six further reviews | Slides |
| 58:00 | Second twelve-minute deep dive | Slides |
| 70:00 | Questions and corrections | Discussion |
| 78:00 | Credit sources and close at minute 80 | Closing |

## Nine forkable agendas

| Example | Episode | Deep dives by catalog number |
| --- | --- | --- |
| [daf-01](../src/fourcast/static/examples/daf-01.json) | Blake, vision and the lives of insects | 179, 125 |
| [daf-02](../src/fourcast/static/examples/daf-02.json) | Active inference, learning and attention | 113, 243 |
| [daf-03](../src/fourcast/static/examples/daf-03.json) | Games, observers and generative models | 249, 257 |
| [daf-04](../src/fourcast/static/examples/daf-04.json) | From a template to a reproducible review | 154, 261 |
| [daf-05](../src/fourcast/static/examples/daf-05.json) | Agent tools, skills and software ecologies | 206, 219 |
| [daf-06](../src/fourcast/static/examples/daf-06.json) | Cognitive integrity and public evidence | 218, 224 |
| [daf-07](../src/fourcast/static/examples/daf-07.json) | Commitments, stewardship and recovery | 220, 190 |
| [daf-08](../src/fourcast/static/examples/daf-08.json) | Broadcasts, books and visual storytelling | 198, 212 |
| [daf-09](../src/fourcast/static/examples/daf-09.json) | Across fields, from geometry to biology | 241, 252 |

The [source index](../src/fourcast/reviewstream.json) contains 126 unique citation keys from the [December 15 catalog snapshot](https://github.com/docxology/docxology/blob/0634510316beade2889ca0b0e0ed4f587b8fd070/data/works.json). Each 2026 record occurs once. Grouping, short labels, and timing are editorial choices. Verify dates, related versions and any late additions before reporting final annual coverage. Confirm a work was actually covered against the recording and the operator's marks.

## Fork the format

Copy one episode's agenda. Keep its three fields and replace segment labels and minutes. Keep rights-cleared slides and citations alongside the show. Run `fourcast --check --bundle my-show.json` to recalculate start times. Choose `review` instead if you prefer one decision per group. See [sharing and private maps](bundles.md) before exporting.
