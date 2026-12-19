# AI Organiser

## Notes for final README (delete later)
- AI mistake: the AI suggested model gemini-2.5-flash, which Google had retired for new users. I read the 404 error and switched to gemini-3.5-flash-lite.
- Decision: owner and due date are left empty when the notes don't give them, so the AI never guesses.
- Decision: today's date is sent in the prompt so "next Friday" turns into a real date.
- Test result (voice note): vague item "groceries" was kept out of the action list and only mentioned in the summary, so the AI did not invent details.
- Improvement idea: add a "needs clarification" flag so vague items like this show up in the app instead of being dropped.
- Test result (shared task): "Sipho and Naledi" was kept as one task with a combined owner. Improvement idea: split shared tasks into one task per person.
- AI mistake #2: the AI-built task list used checkboxes, which did not respond reliably on my phone. I replaced them with "Mark done" / "Reopen" buttons and it worked.
- Bug found in testing: processing the same notes twice created duplicate tasks, and "Plan my day" listed them twice. Fixed by skipping tasks with the same text and due date on save. Limitation: slightly reworded duplicates still get through.
