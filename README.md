# AI Organiser

A small AI-powered tool that turns messy notes into a summary and action items, keeps all tasks in one place, and plans my day.

**Live app:** https://ai-organiser-3mkiexcwlpqexxfnq66enz.streamlit.app/

Note: the live app starts with few or no tasks. Paste one of the files in `samples/` into the "Add notes" tab to try it. The free host can reset the database when the app restarts.

## What it does

- **Add notes:** paste messy text (meeting notes, a voice-note transcript). It returns a short summary and action items with owner, due date and priority.
- **My tasks:** every action item from every note in one list. Filter by Open, Overdue, Due this week and Done, and mark tasks done or reopen them.
- **Plan my day (my twist):** the AI picks up to five open tasks to focus on today, in order, with a one-sentence reason for each.

## How to run it locally

    git clone https://github.com/ayandadimpho/ai-organiser.git
    cd ai-organiser
    python -m venv .venv
    source .venv/bin/activate
    pip install -r requirements.txt
    echo "GEMINI_API_KEY=your_key_here" > .env
    streamlit run app.py

Get a free API key at aistudio.google.com. To test the parser alone: `python parser.py samples/meeting1.txt`

## Decisions I made and why

- **Streamlit:** pure Python, so I could build a working interface fast within the 6 to 8 hour guideline.
- **SQLite:** built into Python, no setup, and enough for a personal task list.
- **Gemini free tier with structured JSON output (validated with Pydantic):** the AI must return a fixed shape, so the app never has to guess at free text. If the output is invalid, it retries once, then shows a friendly error.
- **Never guess:** owner and due date are left empty unless the notes state them. "Someone needs to ask the client" gets no owner. A wrong owner is worse than a missing one.
- **Today's date goes into the prompt,** so "next Friday" and "tomorrow" become real dates.
- **Plan my day only uses task ids from my list,** so the AI cannot invent tasks.
- **Duplicates are skipped** when a task with the same text and due date already exists.

## How I used AI to build it

I built this entirely on my phone using GitHub Codespaces, with Claude (Anthropic) as my coding partner. Claude helped me break the brief into steps, choose the stack, and write the parser, database, app and planner. I ran every piece myself, read the errors, and tested it on three different sets of notes. Gemini is the model inside the product.

## One place the AI got it wrong

The AI-written code used the model `gemini-2.5-flash`, which Google had retired for new users, so the first run failed with a 404 error. I read the error message, which named the replacement, and switched to `gemini-3.5-flash-lite`.

Other problems found by testing:

- The task checkboxes did not respond reliably on my phone. I replaced them with "Mark done" and "Reopen" buttons.
- Processing the same notes twice created duplicate tasks, and "Plan my day" listed them twice. I added a duplicate check and cleaned the existing data.

## Testing

I tested on three different sets of notes, saved in `samples/`:

- `meeting1.txt`: a team sync with an owner, a vague "someone should", a "no rush" task and an undecided topic. The invoice task correctly had no owner, the bug fix was low priority, and the undecided office move was not made a task.
- `voicenote.txt`: a rambling first-person note. "Tomorrow" and "the 30th" became correct dates. The vague "groceries" item stayed in the summary and was not invented into a task.
- `project.txt`: a standup. "Naledi to review Sipho's pull request" got Naledi as owner, the payment bug was high priority and due today, and "someone needs to ask the client" got no owner.

## What does not work yet and what I would improve

- Shared tasks ("Sipho and Naledi") stay as one task with a combined owner. I would split them into one task per person.
- Vague items like "groceries" are not flagged. I would add a "needs clarification" list.
- In first-person notes, the owner is empty when it is obviously me. I would add a setting for "my name".
- Duplicate detection only catches identical wording, not reworded repeats.
- There are no user accounts, so everyone on the live app shares one task list, and the free host can reset the data. I would move to a hosted database with login.
- I would let the user pick the model and add editing of tasks.
