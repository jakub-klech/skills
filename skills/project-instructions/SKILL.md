---
name: project-instructions
description: "Project instructions in Claude (custom instructions, CLAUDE.md): \"add this to the instructions\", \"update the instructions\", \"check whether the instructions say X\", a one-line change, new instructions or a review. Layout, loss check, handover."
metadata:
  version: 2.0.0
---

# Project instructions: new or changed

The most common damage when editing instructions is silent loss: a ban that disappears, a threshold that shifts, an exception that gets shortened. This skill makes sure that only the requested part changes.

## 1. Before you change anything

1. Work on the current text: from the file, the project context or what the user pasted. Never from memory of the conversation. If the sources differ, ask which one is in force.
2. Change only what was asked. Everything else stays character for character: facts, paths, identifiers, thresholds, dates, bans, limits.
3. Change a ban, a limit, an approval requirement, a "without asking" exception or a privacy rule only when the user wrote it explicitly. Your own ideas go into a "To decide" list outside the text.
4. A stale or contradictory fact that the request does not cover stays in the text. Report it outside the text.
5. "Check whether X is there, and add it if not": look for a rule with the same meaning, not just the same words. Present: give the section and a quote, change nothing. Partly present: show the difference and ask. Absent: add it.

## 2. Small change

The "before" fragment occurs exactly once in the text, and the diff between versions shows only the requested lines. Do not rebuild the layout or remove repetitions along the way.

## 3. Skeleton for new instructions

```
# <Project name>

## Role
## Scope
## Out of scope
## Sources of truth
## Working rules
## Writing rules            (optional)
## <Domain sections>        (optional)
## Skills and tools         (optional)
```

- **Role:** who the model is in this project, the goal, the priority. 1 to 4 sentences.
- **Scope:** areas and objects, as a bulleted list.
- **Out of scope:** what belongs elsewhere and where.
- **Sources of truth:** files, databases, paths, order of precedence, what to do without access.
- **Working rules:** verification, order of steps, thresholds, bans, answer format.
- **Writing rules:** what gets written, where and in which format. Every rule says "without asking" or "after approval". If you do not know, ask.
- **Domain sections:** procedures and modes of work.
- **Skills and tools:** name and when to use it, limits.

Do not fill a section with your own content when there is none. Leave it out and report the gap.

## 4. How to write a rule

1. One idea per item.
2. The rule can be checked: "When <condition>, <action>", with a threshold or a number.
3. The exception is in the same item and starts with "Exception:".
4. File, table, status, skill and tool names are in backticks.
5. One perspective: always refer to the user the same way, and address the model in the second person.

## 5. What instructions do not contain

- Repetitions of account instructions or a parent `CLAUDE.md`. A rule that is only similar (different threshold, exception, narrower scope) is not a repetition and stays.
- Values that live elsewhere: budget, configuration, schedule. Point to the source.
- Temporary state with a date. That belongs in a separate status file.
- Things that do not exist: check every skill, file, table and tool by reading it.
- Secrets.

## 6. Check before handing over

Compare the new version with the previous one sentence by sentence, ideally with a diff. "I read it and nothing is missing" is not evidence.

- [ ] Every number, date, identifier, path and name from the previous version is in the new one or in the change list.
- [ ] Every sentence with "not", "never", "only", "always", "limit", "after approval", "without asking" or "exception" has a counterpart of the same strength.
- [ ] Every removed sentence has a stated reason.
- [ ] Every new sentence follows from the request.
- [ ] No comments to the reader and no "to be completed" markers.

## 7. Handover

1. The full text to paste, not a fragment. For a file in a repository: a change in the file and a diff.
2. Next to it, briefly: what was added, removed and moved and why, the "To decide" list, contradictions you noticed.
3. Keep versions in a git repository or in `<project>-v<N>.md` files so that you can go back.
4. The user pastes the instructions into the project settings. Say "in force" only after they confirm.
