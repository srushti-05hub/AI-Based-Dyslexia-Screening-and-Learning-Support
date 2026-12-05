# Dyslexia Awareness and Support — Learning Platform (Streamlit)

A gentle, gamified Streamlit app for dyslexia detection exercises, therapy modules, and learning games. Uses a dyslexia-friendly font (OpenDyslexic) and calm theme.

## Features
- Detection: reading pace proxy, masked-word guessing, letter writing (canvas)
- Therapy: phonological drills, RAN (rapid automatized naming)
- Games: phoneme choice, word scramble, matching, typing
- Progress: simple SQLite-backed score history and charts

## Tech
- Streamlit multipage app (`streamlit_app.py` + `pages/`)
- SQLite via SQLAlchemy (`backend/`)
- Optional webcam dependencies present; current detection uses lightweight estimates

## Install
```bash
python -m venv .venv
. .venv/Scripts/activate  # on Windows PowerShell use: .venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## Run
```bash
streamlit run streamlit_app.py
```

## Notes
- Font: Using OpenDyslexic via CDN for dyslexia-friendly rendering. If you specifically need a different font, replace the link in `streamlit_app.py`.
- Theme: configured in `.streamlit/config.toml`.
- Data: SQLite database stored at `./piyuuu.sqlite3` by default. Set `PIYUUU_DB_DIR` to change location.

## Project Structure
```
streamlit_app.py
pages/
  1_🧪_Detection.py
  2_🧩_Therapy.py
  3_🎮_Games.py
  4_📈_Progress.py
backend/
  db.py
  repo.py
components/
  ui.py
services/
  eye_detection.py
  games.py
  therapy.py
.streamlit/
  config.toml
requirements.txt
README.md
```

## Disclaimer
This is not a medical device or diagnostic tool. It is a learning support prototype inspired by multi‑sensory, structured literacy principles.



