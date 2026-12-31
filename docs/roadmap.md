# Roadmap

Recorded for later. Nothing here is built, and nothing starts without the maintainer's word.

## v0.24.0

- [x] **Ask about unclear file names.** The folder check asks what a file is, who sent it and
  whether it's a corrected version, and remembers the answer in Files Received.
- [ ] **More than one payer in the tracker.** Show "1 of 2 received" in the Document
  Checklist (Files or Status) when a form is expected from several payers, such as two
  W-2s. Today only the folder check's report says it, and only when last year's payers
  were listed; the row stays Waiting or Late until every one is in.
- [ ] **`TODAY()` in every edition.** Confirm in a real build from each edition (Claude,
  Gemini, Copilot, Agensi) that the Status formulas use `TODAY()`, not a typed date. The
  build rule in all of them says so (checked for v0.23.0). Only a sample workbook may fix
  a date.

## Parked, not cancelled

- **Copilot inside Excel:** an edition for the Copilot pane in Excel.
- **Microsoft Marketplace:** the skill wrapped as a plugin package. Needs a verified
  publisher account in Partner Center and Microsoft's certification.
- **Google Cloud Marketplace / Gemini Enterprise:** a hosted agent, not a skill `.zip`.
