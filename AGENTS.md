# Bias Voltage DAC project continuity

When continuing project work, read `docs/project_state.md` first, then the current experiment log it links. Check the relevant specifications and reports as needed. Do not rely on chat recollection alone.

Maintain three layers: a concise current state, dated experiment records, and weekly/sprint reports. Update state and the current log after meaningful results or decisions; do not rewrite reports after every UI click. Record confirmed observations, image estimates, hypotheses, user-reported actions and proposed tests distinctly. Preserve earlier results and label corrections.

The user archives important images manually in OneNote. Prefer reading the recorded local Temp image when needed. If it is unavailable, tell the user which image/test is missing and ask them to resend it. Do not assume direct access to OneNote or claim every screenshot is permanently archived. Keep image paths and captions in experiment records; do not automatically duplicate all images into this repository.

Reports are concise English. Copy the weekly template; never edit it directly. Tuesday mentor feedback belongs to the current week's report and is addressed during weekend work. Track results and unresolved items explicitly. Weekly and sprint reports are separate deliverables. Week 7 requires both; preserve a closing session summary and remind the user at wrap-up. Never submit or message the mentor without authorization.

This repository is local documentation/model work. Cadence design files and simulation runs are on ASICFab, a separate remote Linux environment. Follow the remote-access instructions supplied by the user for any SSH work; do not treat local files as the remote design. Do not overwrite simulation state or change device sizes merely to investigate an observation.

Working specifications are in `docs/specs/`; provisional targets are not mentor approval. At resumption, reconcile new evidence with the state file and keep the next action precise.

Weekly report delivery preference: provide both an editable Word (.docx) report and a corresponding PDF every week. Export the PDF from the final Word version, verify matching content and pagination, and link both deliverables. This preference was explicitly requested on October 17, 2026.

Update November 1, 2026: while weekly work is ongoing, update only the Word report. Wait until the user explicitly says “这周任务结束” before generating/updating the corresponding final PDF. This supersedes the earlier preference to synchronize PDF on every interim edit. Retain Word plus matching PDF as the weekly closeout deliverables. Internal temporary rendering for Word QA is permitted; do not overwrite or describe the older delivered PDF as current during interim Word-only updates.


## Report image and settings policy

User preference confirmed November 22, 2026. Apply to weekly and sprint reports going forward, and to revisions of the current reports:

- Include supplied circuit/topology schematics and testbench schematics as original figures in the relevant weekly and sprint reports. Preserve circuit connections and readable labels. Identify superseded or incorrect construction versions clearly when retaining them as history.
- Include all supplied simulation result plots and waveforms relevant to the reported work, including overview and zoomed/marker views. Retain numerical readings, units, timing and analysis alongside the figures; tables do not replace these plots.
- Record settings as structured data or concise text, not screenshots by default. Voltage-source/property dialogs, pulse settings, ADE configuration panels and similar setup screens should be transcribed into tables with signal/source name, values, units and timing. Do not include their original screenshots merely to fill out the record. Separate confirmed settings from intended or unverified settings.
- Select other images, such as symbols, at the assistant's discretion according to their explanatory or archival value. No blanket requirement to embed every UI screenshot.
- Preserve parameter data and experiment provenance when omitting settings images. Keep source paths in the experiment log where useful. A later explicit user request for a particular image overrides this default.
- Detailed reporting has no fixed page limit when requested; prioritize useful evidence and analysis rather than settings screenshots that consume space.
