# SmartStudy AI – Student Study Assistant

A beginner-friendly student assistant built with Python and Streamlit.

## Features
- Study timetable generator
- Assignment/task manager with local saving
- Multiple-choice practice quizzes
- Rule-based study advisor
- Dashboard with task progress and study time summary

## Requirements
- Python 3.10 or newer (Python 3.11 or 3.12 is recommended)
- VS Code
- Internet connection for the initial package installation

## Setup in VS Code (Windows PowerShell)

1. Extract the ZIP file.
2. Open the `SmartStudy_AI` folder in VS Code.
3. Open Terminal > New Terminal.
4. Create a virtual environment:

   ```powershell
   py -m venv .venv
   ```

5. Activate it:

   ```powershell
   .\.venv\Scripts\Activate.ps1
   ```

   If PowerShell blocks activation, use this for the current terminal only:

   ```powershell
   Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
   .\.venv\Scripts\Activate.ps1
   ```

   Or skip activation and use `.venv\Scripts\python.exe -m pip` and
   `.venv\Scripts\python.exe -m streamlit` in the commands below.

6. Install dependencies:

   ```powershell
   python -m pip install --upgrade pip
   python -m pip install -r requirements.txt
   ```

7. Run the application:

   ```powershell
   python -m streamlit run app.py
   ```

8. Streamlit will show a local address, usually `http://localhost:8501`.
   Open it in your browser.

## Saving data
Tasks are saved in `student_data.json` in the project folder. The file is
created automatically after you add or update a task.

## Notes
- No API key is required.
- The study advisor uses beginner-friendly rule-based logic. It is not a
  generative AI model.
- Quiz questions are built into the project and can be extended in `app.py`.
