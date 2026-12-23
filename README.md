# Healthcare Information Assistant

## Run (Windows)
1. Install Python from python.org (tick "Add to PATH").
2. Get an API key at https://aistudio.google.com/api-keys
3. Unzip, open Command Prompt inside the folder, then:

       pip install -r requirements.txt
       set GEMINI_API_KEY=paste_your_key
       python -m streamlit run app.py

Mac/Linux: use `export` instead of `set`.
Tests: `python evaluate.py`
If you get a model or quota error: `set GEMINI_MODEL=gemini-3.5-flash-lite`
Never put your key in the code or share it.

## Before submitting
The files in data/ are short summaries written with AI help. Check each against its WHO link.
