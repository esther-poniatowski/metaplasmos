# Obsidian check

This note checks two claims that no test can check: Obsidian renders the embeds of a main note, and Obsidian resolves a heading path that skips a level.

1. Open `out/report/main.md` in reading view. Three embeds must render: the introduction, the estimation part and the closing part.
2. Each link below names a nested heading of `notes/methods.md` and must jump to the heading "Bounds". The second link skips the level of "Estimation".

- [[methods#Methods#Estimation#Bounds]]
- [[methods#Methods#Bounds]]
- [[methods#Estimation#Bounds]]
