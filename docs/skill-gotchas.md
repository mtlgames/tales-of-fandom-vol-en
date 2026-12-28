# Skill gotchas

One line each: the skill reference file it belongs in, then the fact.

- `setup.md` (GUI keyboard check): PCSX-Redux qa-3 drops keys posted with PostMessage; it needs a real key event while its window is in front (`humanqa.bring_to_front`), and `pad.getButton` only changes once the game polls the pad, so send keys after the first interactive screen (here frame 1,000+), not during the BIOS boot.
- `setup.md` (PCSX-Redux launch): `pcsx-redux.exe` is a launcher; the window and the emulation belong to its child `pcsx-redux.main`. Killing only the launcher's PID leaves the child running: use `taskkill /T` on the launcher's PID, and look windows up by the child's PID.
