---
name: shorts-studio
description: Produce and revise YouTube Shorts, vertical explainers and series. Use for hooks, script reviews, brand books, teleprompters, timed captions, voice cleanup, animation, optional browser-based production, multi-platform publishing, comments and analytics. Matches шортс, суфлёр, монтаж, озвучка, брендбук серии and статистика канала. Use only requested stages.
---

**English** · [Русский](SKILL.ru.md)

# Shorts Studio

For cross-posting, comments, per-release reporting or dashboards, follow [distribution](references/distribution.md). A scheduled statistics run is read-only on every platform.

Reply in the user's language. Read the [production guide](references/production.md) and [commands](README.md) or their [Russian](references/production.ru.md) [equivalents](README.ru.md). Resolve scripts relative to this SKILL.md. Keep episodes outside the installation. Use Python 3.10+ in UTF-8 mode with -B.

1. Find the existing project card, latest accepted cut and rejected changes. Identify account, audience, one question, evidence, payoff, constraints, language, authorization and desired endpoint. Reuse an existing project. For a new episode run init with a unique folder and channel key. Replace sample data before delivery. Read the private channel account and episode brand. Read account.json from the channel folder printed by doctor. When require_browser is true, check Local Browser readiness at intake. Verify the selected model and site separately. Treat missing IDs as unverified. Consult the private brand source path when supplied. Do offline steps if disconnected.
2. Start from the actual source. For supplied speech mark breaths, stress and punch lines before designing shots. Otherwise prepare two specific hooks, choose one and write a speakable script. Use one verifiable result, show it early and deliver the promised answer. Verify numbers, dates and names. Keep a technical review separate from a comedy pass. Use the [browser workflow](references/production.md#browser) only within explicit authorization. Never substitute providers.
3. Make the episode.json timeline and kit. Review the prompter, shot list, evidence, separate takes and timed SRT. After recording retime to real words. Only create requested voice or effects. For selected local synthesis use $voice-director and its verification workflow. For an existing voice use clean on a copy and compare at equal perceived level. Keep silence when requested.
4. Use render --preview for layout. For custom motion build an actual scene, animate and inspect a short test, then insert the resulting footage. Match lip closures and gestures to voice. Show real evidence when demonstrating software. An animated counter is never proof. Render full size and inspect the whole result, including audio. Preserve old versions. A sound-only change must retain the approved video stream.
5. For a publishing request follow [channel checks](references/production.md#youtube). Keep local review separate from uploading, scheduling and publishing. No public release, private upload, paid generation or transmission of unpublished assets without matching authorization. Never send tokens, session state, private folders or unrelated transcripts. Log the actual outcome. For analytics use the requested time window and channel, separate missing data from zero and recommend one measurable experiment.
6. Deliver the requested files and paths, actual checks, open decisions and any unverified claims. Distinguish a generated preview, a manually reviewed cut and a live post. Only promote an accepted style change with save-brand. Never overwrite an earlier episode.
