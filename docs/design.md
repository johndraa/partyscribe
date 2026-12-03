# Party Scribe — Design Doc

*Last updated 2026-11-24. New chats: read this first. Update it whenever a decision changes.*

## Goal

Turn each Dungeons and Dragons session recording into a written chronicle in a Google Doc. It should read like handwritten campaign notes, as if written by a scribe traveling with the party. It should not read like a script or a session recap.

It is meant to be a portfolio project: Python, an AI pipeline, and measurable results.

- **Style reference:** the User's Curse of Strahd notes (Google Doc): https://docs.google.com/document/d/17DMt9UCIDpliB3JsAXOTUOb3RTsNLl9AEidAfXX3yQg
- **Out of scope:** images and page breaks. The User adds those by hand.

## Core decisions

- **Language:** Python.
- **Recording:** use the Craig bot (craig.chat). Free for up to 6 hours of recording, puts each speaker on their own track, and keeps tracks in sync.
- **Don't build our own recorder.** Discord has required DAVE end-to-end voice encryption since March 2, 2026, and Pycord's docs warn that recording may not work because of it. That's why we use Craig.
- **No speaker labeling needed.** Each track is one Discord user, and a config file maps that user to a character.
- **Table size:** 6 players plus a DM, so 7 tracks per session.
- **Output:** each campaign gets its own new Google Doc.
- **Combat is left out.** Each fight becomes a one-line bridge, plus any death, anyone going down, or a standout moment.
- **Get the table's consent before recording.**

## Pipeline

1. **Record:** `/join` Craig when the session starts, `/stop` when it ends, then download the multi-track zip.
2. **Map tracks:** `players.yaml` maps each Discord username to a player and character, plus which user is the DM.
3. **Transcribe** each track with faster-whisper. Turn on its silence filter (VAD) so silence gets skipped, and put glossary names in its starting prompt.
4. **Merge** all tracks by timestamp into one transcript: `[1:12:33] Character Name or DM: "..."`
5. **Extract (LLM pass 1, one chunk at a time).**
   - Tag every line as one of: in character, out of character, combat, DM narration, or a specific NPC by name.
   - Output a list of events as JSON, validated with Pydantic:
     - actions
     - reported speech
     - day changes (long rest or waking up)
     - new NPCs
     - who was present
     - notable loot
     - fights: who or what was fought, how it ended, anyone going down or dying, and any standout moment
     - in-world text, word for word (letters, scrolls, riddles, prophecies, the DM's read-aloud passages)
6. **Update the campaign record:** day counter, party list (alive or dead), NPCs, places, notable loot and glossary.
7. **Write (LLM pass 2):** turn only the event list into one paragraph for the session, in the scribe's voice. The writer never sees raw transcript lines. If it does, the output reads like a script.
8. **Check (LLM pass 3):** match each sentence to an extracted event and flag any that don't match.
9. **Publish** with the Google Docs API to the campaign's own doc. Create it on the first run and save its ID in the config. Append a "Day N" heading when a new day starts, then the session's paragraph.

## Scribe style rules

- **Who's writing:** an unnamed companion traveling with the party. Use "we," and name every player character in the third person.
- **Tone:** plain and serious. No snark, jokes or commentary. Record ridiculous moments with a straight face. Write in past tense.
- **Shape:** plain, dense, in the order things happened.
  - **One paragraph per session.** If a new in-game day starts partway through a session, put the "Day N" heading there and continue the session's text under it.
  - **Transitions tell the reader something:** when ("As night fell…"), where ("At the gates of Krezk…"), why ("Needing wine to earn Krezk's trust…"), what just happened ("With the blights dead…"), or who ("Meanwhile, Rhaegar…"). Often the best choice is no transition at all, just start with the person ("Ezmeralda gave us a tarot reading.").
  - **Avoid:** "then," "afterwards," "after defeating," and starting two sentences in a row with the same word.
- **Conversations:** reported speech ("He told us that…"), with more detail than the handwritten notes about who asked what.
- **Exact quotes:** only for in-world text (letters, scrolls, riddles, prophecies, the DM's read-aloud passages), in italics.
- **Combat:** written as part of the story ("…and a fight broke out." / "With the guards dead, we…"), plus any death, anyone going down, or a standout moment. Never mention combat as a game mechanic.
- **Loot:** only notable items. Amounts aren't needed.
- **No game mechanics mentioned:** no dice, checks or rolls, no rulebook spell names, no "short rest" or "combat begins." Describe what happened in the world. Instead of saying someone cast Detect Evil and Good, say "Rhaegar called on his god to look into Irena's heart, and found no evil in her."
- **Split party:** write what each group did in the same paragraph, as it happened. Example: "Meanwhile, Rhaegar and Belinda…"
- **No made-up details:** only include feelings, atmosphere, weather or dialogue that appear in the events.

## Glossary

There are two kinds of entries:

- **Keep:** the group's own terms. They stay exactly as written, each with a one-line definition so the LLM knows it's something a character did and doesn't treat it as talk about the game.
  - Example: **table top:** one person gets on their hands and knees behind someone, and another person pushes that someone over so they fall hard. A real action.
- **Translate:** game mechanics, which get described as what happened in the world.

The glossary also holds names (people, places, items) so transcription spells them right. When an unfamiliar word keeps coming up, the tool asks the User once whether to keep it or translate it. Each campaign gets its own glossary.

## Accuracy testing

- **Example sessions:** for 2–3 sessions, record them and also have the User write notes by hand as usual. Those pairs are the best writing examples and the test set.
- **Hand-labeled sample:** label about 200 lines from one session, spread across all 7 tracks, then measure how often the speaker and NPC are right, and how well it sorts in-character talk, out-of-character talk and combat.
- **Names:** count name errors with and without the glossary.
- **Made-up details:** the share of sentences the check pass flags.
- **Comparison:** its session paragraph side by side with the User's handwritten notes for the example sessions.
- **Cost:** cost and run time per session.

## Code quality

- Pydantic schemas for all LLM output, with retries when it comes back malformed.
- Caching by file hash, so reruns skip transcription.
- pytest with short audio clips and fake LLM responses. GitHub Actions runs the tests on every push.
- A command-line entry point and Docker.
- README with an architecture diagram, sample output and the results table.
- Optional: a FastAPI and React page to upload the zip, review the session paragraph, then publish.

## Known gotchas

- **The DM's track** holds narration and every NPC in one voice. Working out who's talking from context is the hardest part.
- **Whisper mangles fantasy names.** Put glossary names in Whisper's starting prompt.
- **A 4-hour session is 30,000+ words.** Extract events one chunk at a time, then write the paragraph from the combined event list. One giant prompt gives you mush.

## Build order

1. Craig zip → merged transcript.
2. Extract and write → session paragraph as markdown. Compare it with handwritten notes.
3. Publish to the campaign's Google Doc.
4. Glossary and campaign record that update themselves.
5. Accuracy tests, automated tests and README.

## Summary

Built a Python pipeline that turns 4-hour, 7-speaker Discord recordings into written story chronicles in Google Docs: per-speaker Whisper transcription, LLM dialogue attribution and event extraction with schema-validated output, and Docs API publishing. Reached X% speaker attribution accuracy on a hand-labeled session; a custom glossary cut name errors from X% to Y%.

## Open questions

- Which LLM API to use.

## Sources

- Craig limits (tested Nov 2026): https://iamtypist.dev/blog/how-to-record-discord-audio
- Discord DAVE enforcement: https://thenextweb.com/news/discord-end-to-end-encrypted-voice-video-all-users
- Pycord recording warning: https://docs.pycord.dev/en/master/api/voice.html
