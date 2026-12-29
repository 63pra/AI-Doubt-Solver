# AI Doubt Solver

A study helper app where students can ask a doubt and get a step-by-step answer from AI.
You can type the question or upload a photo of it. I made it with Python, Streamlit and
the Claude API.

## Features

- Ask a doubt by typing or by uploading a photo of the question
- Choose subject and level (school, college, competitive exam)
- AI explains the answer step by step in simple words
- All doubts are saved, with search, subject filter and bookmarks
- Practice quiz: enter a topic and get 5 MCQs, then check your score
- Dashboard with total doubts and doubts by subject

## Tech used

- Python
- Streamlit (UI)
- Claude API (`anthropic` package)
- SQLite (to save doubts)
- Pandas (dashboard)

## Files

```
app.py   - Streamlit pages
ai.py    - prompts and calls to the Claude API
db.py    - SQLite table and queries
```

## How to run

1. Install the packages:

```
pip install -r requirements.txt
```

2. Get an API key from https://console.anthropic.com, copy `.env.example` to `.env`
   and put your key in it.

3. Run the app:

```
streamlit run app.py
```

## How it works

- When a doubt is submitted, `ai.py` builds a prompt with the subject, level and question
  and sends it to Claude. If there is a photo, it is sent as a base64 image with the prompt.
- The answer is shown on the page and saved in `doubts.db`.
- For the quiz, Claude is asked to reply only in JSON, which is then read with `json.loads`
  and shown as radio buttons.

## What I learned

- Calling an AI API from Python and writing prompts
- Sending images to the API
- Getting JSON output from the AI and handling it
- Saving data in SQLite and building a UI with Streamlit
