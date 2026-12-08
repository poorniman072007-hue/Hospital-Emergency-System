# Hospital Emergency Management System — Web Prototype

A beginner-friendly Streamlit web prototype for the Hospital Emergency Management System.

## Features
- Dashboard with patient, priority, doctor, and bed statistics
- Patient registration with priority selection
- Patient search by ID or name
- Update patient priority, status, and assigned doctor
- Doctor availability management
- Hospital bed capacity management
- Recent activity history
- Local JSON storage in `hospital_data.json`

## Run on your laptop

1. Install Python 3.10 or newer.
2. Open Command Prompt or the VS Code terminal in this folder.
3. Install the dependency:

   ```bash
   python -m pip install -r requirements.txt
   ```

4. Start the app:

   ```bash
   python -m streamlit run app.py
   ```

5. A browser tab should open. If it does not, copy the local address shown in the terminal (usually `http://localhost:8501`) into Chrome.

## Important
This is an educational prototype. Use fictional sample data only. It is not a certified hospital information system and must not be used for real patient care or clinical decisions.

The app saves data locally in `hospital_data.json` in the project folder. Keep that file with the app if you want to retain your demo records.
