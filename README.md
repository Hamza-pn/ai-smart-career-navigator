# AI Smart Career Navigator & Skill Development Advisor

A Streamlit app that reads a PDF resume, compares it with 28 job roles, shows
the missing skills and builds a simple learning roadmap. The results appear on an
interactive career map: roles closer to the centre are better matches.

The results are guidance only. They do not guarantee employment.

## Features

1. Upload a PDF resume and find its skills and frequent keywords.
2. Compare the resume with job roles using TF-IDF and cosine similarity.
3. See every role on the career map, placed by its estimated score. If the best score is
   below 50%, the page says that there is no strong match.
4. Click a role on the map, or choose it from the list, to see which skills are missing.
5. Get a week-by-week learning roadmap and download it as a CSV file.

## How to run

You need a Windows computer.

1. On this GitHub page, click the green **Code** button and choose **Download ZIP**.
2. Right-click the ZIP file, choose **Extract All**, and extract it to the Desktop.
3. Open the extracted folder and double-click `python-3.14.6-amd64.exe` to install Python.
   On its first screen, tick **Add python.exe to PATH**, then click **Install Now**. Skip
   this step if the computer already has Python 3.10 or newer.
4. Double-click `start.bat`. Windows may show a warning, because the file came from the
   internet: choose **More info**, then **Run anyway**.

`python-3.14.6-amd64.exe` is the official, unchanged installer from
https://www.python.org/downloads/release/python-3146/. The app was tested with Python
3.12 and 3.14.

The first start installs the libraries, so it needs the internet and can take several
minutes. After that, `start.bat` only starts the app and opens the browser. Close its
window to stop the app.

In VS Code, open `main.py` and press the Run button at the top right. It does the same
job as `start.bat`. To stop the app, press Ctrl + C in the terminal.

To do the same by hand, open this folder in CMD or PowerShell and run:

```powershell
python -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python -m streamlit run app.py --server.address localhost
```

Keep the project in a short location, such as the Desktop. Deep inside other folders,
the installation can fail, because Windows limits the length of a file path.

The app opens at http://localhost:8501. If you have no resume ready, choose one
of the samples on the first page.

## How to test

```powershell
.venv\Scripts\python -m pytest
```

## Project structure

| Path | Purpose |
|---|---|
| `python-3.14.6-amd64.exe` | Official Python installer for 64-bit Windows |
| `start.bat` | Double-click to install (first time) and start the app |
| `main.py` | Run it in VS Code to install (first time) and start the app |
| `app.py` | The Streamlit dashboard; `main.py` and `start.bat` start it |
| `ui/landing.py` | First page: resume upload and samples |
| `ui/results.py` | Results page: map, skill gap, roadmap, comparison, details |
| `ui/career_map.py` | Prepares the data of the career map |
| `ui/career_map.js`, `ui/career_map.css` | Draw the career map in the browser |
| `ui/components.py` | Small pieces that both pages use |
| `static/` | Style sheet, logo and the two fonts |
| `.streamlit/config.toml` | Theme colours and app settings |
| `navigator/career_navigator.py` | Main class that joins the others |
| `navigator/data_manager.py` | Loads and cleans the CSV files (Pandas) |
| `navigator/resume_parser.py` | Reads text from the PDF |
| `navigator/skill_extractor.py` | Finds skills and keywords |
| `navigator/job_matcher.py` | Scores the roles (NumPy, Scikit-learn) |
| `navigator/skill_gap.py` | Finds the missing skills |
| `navigator/roadmap.py` | Builds the learning plan |
| `navigator/charts.py` | Matplotlib charts |
| `data/` | `job_roles.csv` and `skills.csv` |
| `samples/` | Three invented demo resumes, and a harder two-column test resume |
| `tests/` | Automated tests |

## How to change the data

- **Add a skill:** add a row to `data/skills.csv`. Separate aliases with `|`.
  `level` is 1 (foundation), 2 (intermediate) or 3 (advanced).
- **Add a job role:** add a row to `data/job_roles.csv`. Every skill must already
  exist in `skills.csv` with the same spelling. The app reports an error if not.

Restart the app after changing a CSV file.

## Design

The design is a night navigation chart. Yellow marks the target role and the main
actions, green marks skills you have, and coral marks core skills you still need. Icons,
line styles and text say the same thing, so colour is never the only sign.

The accessibility rules come from the open-source
[UI UX Pro Max](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill) design skill
(MIT licence). The National Park and Work Sans fonts are included under the SIL Open Font
License (`static/NationalPark-OFL.txt`, `static/WorkSans-OFL.txt`), so the design also
works without an internet connection.

## Limitations

- The dataset was written by hand for this project. It is not taken from live
  job adverts, and the learning weeks are rough estimates.
- Only skills listed in `skills.csv` can be found.
- The app finds words, not ability. "I do not know Python" still counts as Python.
- Scanned resumes are not supported, because they contain no readable text.
- Resumes must be in English.
