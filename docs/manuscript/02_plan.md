# Planning a review that can run late

Consider a ReviewStream 2026 episode devoted to the year’s publications. The example gives the producer an eighty-minute budget. Each row of the bundle assigns a label, a role and a duration in whole minutes. A role names a job such as Slides. The binding supplied at launch identifies the scene that performs that job on this installation. A colleague can rehearse the same sequence against a different set of cameras and cards.

## Matching an agenda to a studio

Load the portable plan with `--bundle`. Use `--bindings` for the local profile, collection and scene identifiers. Check the first and last card and the cards adjacent to the break. A list shifted by one row may contain entirely valid identifiers. Reading the paper title on both sides of the break tests the correspondence that a successful lookup cannot establish.

The shipped example groups twelve short reviews into two sets of six. Each set takes eighteen minutes at three minutes per paper. A twelve-minute discussion brings each block to thirty minutes. Between them the operator has five minutes for a break. The remaining time covers the opening, questions and close.

![Each bar spans the same eighty minutes. Dark sections pair short reviews with a longer discussion. The pause symbol marks a full break, and the narrow red segment marks the close. The lower bar restores the original start of the second discussion by deferring one paper.](figures/agenda.svg){#fig:agenda}

## Recovering three minutes by deferring one paper

The first discussion should end at minute thirty-five. Suppose it reaches minute thirty-eight. Shortening the break would remove time reserved for checking the next source. Instead, keep the full break and begin the second group at minute forty-three. Five short reviews then fill fifteen minutes. The longer discussion still begins at minute fifty-eight. Questions start at seventy and closing begins at seventy-eight.

The arithmetic depends on the granularity of the plan. The eight-row example has one completion decision per group of short reviews. Deferring that row would defer all six papers. To track individual works, split both grouped rows into six entries each before starting. This produces eighteen entries with the same total duration. Give each entry a distinct title. Regenerate the bindings after editing the bundle. The loader checks its digest and expects a scene identifier for every row.

Use **Defer** on the paper that moves, then **Progress** and **Next pending** to select the next topic. Deferring changes a status. The desk keeps the original planned offsets, so the lower bar is the producer’s revised schedule. During a grouped run, leave a note naming the omitted work.

## Matching the run clock to the final edit

The segment countdown belongs to the current discussion. The run clock spans topics. A media file has a third time base. If recording began ten seconds after the run clock, a mark at six minutes corresponds to five minutes and fifty seconds of continuous recording. A pause or deleted passage breaks that simple offset.

In **Log**, preview a signed offset to shift all chapter times together. Edit individual timestamps where the recording paused. Preview the result again before exporting. The private log retains the original time base. Export it before closing the tab. For each candidate chapter, locate a spoken title or visible page change in the final edit. Compare those landmarks at the start and end of each uninterrupted interval. A mark documents an operator decision. The edited media determines the timestamp a viewer can use.
