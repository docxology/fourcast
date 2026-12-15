# DAF ReviewStream 2026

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
