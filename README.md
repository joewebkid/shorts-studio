**English** · [Русский](README.ru.md)

# Shorts Studio

**One episode, one question, one verifiable answer.** Write a recordable script, animate a vertical edit, replace a voice track without rebuilding the picture and compare results across episodes.

[Production notebook](references/production.md) · [Skill instructions](SKILL.md) · [Shared installer](https://github.com/joewebkid/codex-skills)

## Install

Use Git, Node.js 22.16+, Codex CLI and Python 3.10+ with venv. The second command installs Pillow and a packaged FFmpeg in a private environment.

```sh
npx github:joewebkid/codex-skills install shorts-studio --en
npx github:joewebkid/codex-skills setup shorts-studio --en
```

Restart Codex. Example request

> $shorts-studio Prepare a 35-second Short for channel demo from my report. Start with two hooks and a prompter. I will record my voice. Keep everything local.

Offline editing needs no browser. Optional [Local Browser](https://github.com/joewebkid/local-browser) requires Windows, Chrome and PowerShell 7. [Voice Director](https://github.com/joewebkid/voice-director) is optional. Replace studio with your own profile ID. Reuse an existing registration when available.

```sh
npx github:joewebkid/codex-skills install local-browser voice-director
npx github:joewebkid/codex-skills setup local-browser studio
npx github:joewebkid/codex-skills setup voice-director
```

## First episode

Run from the skill folder, usually ~/.codex/skills/shorts-studio. Use python3 on Unix. The example uses a new project outside the installation. Substitute an absolute path for real work.

```sh
python -B -X utf8 scripts/studio.py init ../../../ShortsDemo --channel demo
python -B -X utf8 scripts/studio.py doctor ../../../ShortsDemo
python -B -X utf8 scripts/studio.py kit ../../../ShortsDemo
python -B -X utf8 scripts/studio.py render ../../../ShortsDemo --preview
```

Replace sample data in episode.json. Set line for spoken text, caption for brief callouts, headline for the hook, seconds for timing and evidence for the source. Set visual to a local video with offset in seconds. Insert audio is excluded. Use bars for two counts. Remove bars when there is no comparison. Limit callouts to two lines. Retime after recording.

Every build gets a new exports/vNN with a keyboard prompter (Space and arrows), full SRT, style snapshot and review checklist. Rendering adds the first frame, silent picture, optional mix and checksums. Preview at 540×960 or omit --preview for 1080×1920. The decoder check cannot assess content, speech, readability or permissions.

## Audio

Save your recording as voice/take.wav. Set effect to click or paper on selected scenes for short noise effects. An unmarked track is silent. Skip audio commands to preserve silence. This example follows the initial preview in a fresh project.

```sh
python -B -X utf8 scripts/studio.py clean ../../../ShortsDemo --audio ../../../ShortsDemo/voice/take.wav
python -B -X utf8 scripts/studio.py effects ../../../ShortsDemo
python -B -X utf8 scripts/studio.py render ../../../ShortsDemo --audio ../../../ShortsDemo/voice/v01/clean.wav --fx ../../../ShortsDemo/effects/v01/fx.wav
python -B -X utf8 scripts/studio.py remix ../../../ShortsDemo --picture ../../../ShortsDemo/exports/v03/picture.mp4 --audio ../../../ShortsDemo/voice/v01/clean.wav
```

remix copies the video stream and replaces all sound. Add --fx to retain effects. Tracks start at zero. Overlong speech stops the mix.

## Channels and brand

Each `~/.shorts-studio/channels/<key>/` has account.json and brand.json. Override the root with SHORTS_HOME. Use a unique key per channel. Configure handle, verified channel_id, creative_profile, studio_profile, script_model, video_model and require_browser. The flag asks the agent to check browser access before external work. Doctor checks local paths only. Never store passwords here.

Edit the episode brand.json. The template uses ink, paper, accent, label, fps and local font path. Voice, motion and editorial rules guide the agent. Promote approved edits to future episodes. Previous versions remain in history.

```sh
python -B -X utf8 scripts/studio.py save-brand ../../../ShortsDemo
```

<a id="metrics"></a>
## Publishing and analytics

For cross-channel distribution plans, local dashboards, comments and snapshots, see [the board guide](references/distribution.md). Run python scripts/board.py --channel KEY to refresh the private HTML from local records. The helper does not post by itself.

Gemini, Neon, Veo and YouTube Studio are agent-guided browser steps subject to access and permission. Scripts do not contact providers or auto-publish. Map export headings to this UTF-8 CSV schema. Use YYYY-MM-DD dates. Leave missing values blank. Extra columns are preserved.

```sh
channel_id,video_id,start,end,views,engaged_views,likes,comments
```

```sh
python -B -X utf8 scripts/studio.py stats ../../../ShortsDemo --csv ../../../ShortsDemo/report.csv
```
