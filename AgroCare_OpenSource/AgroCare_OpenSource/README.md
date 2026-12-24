# AgroCare — Open-source crop health awareness application

A Flask + SQLite starter application for farmer registration, multilingual crop-disease awareness, secure plant-photo uploads, basic soil-report recording, pesticide-safety education and an admin view.

## Current features
- Farmer registration and login with Werkzeug password hashing.
- Farmer profile: name, email, mobile, village, district, primary crop and optional experience.
- English, Kannada and Hindi interface translations.
- Crop-specific disease awareness examples for rice, tomato, potato, cotton and chilli.
- Disease pages: symptoms, possible causes, management and organic/biological awareness.
- Authenticated plant-photo upload (JPG/JPEG/PNG/WEBP; 5 MB maximum), image validation and per-user access control.
- Soil laboratory values can be recorded against the farmer's account.
- Pesticide safety checklist.
- Admin dashboard for registered farmer and upload overview.
- SQLite database created automatically.

## Important limitation — image diagnosis
This version **does not contain a trained AI image-classification model**. It accepts and stores plant images and lets the farmer select the crop and (optionally) a suspected disease. It deliberately does not invent an AI prediction. To add actual image diagnosis, a properly trained and evaluated model must be integrated and validated on local crop images; its output should be labelled as a prediction, not a confirmed diagnosis.

## Run locally (Windows / VS Code)
1. Extract the ZIP.
2. Open the `AgroCare_OpenSource` folder in VS Code.
3. Open Terminal in that folder.
4. Create and activate a virtual environment:

   ```powershell
   py -m venv venv
   .\venv\Scripts\Activate.ps1
   ```

   If PowerShell blocks activation, run `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass` in that terminal, then activate again.

5. Install dependencies:

   ```powershell
   pip install -r requirements.txt
   ```

6. Set a secret key for the current PowerShell terminal:

   ```powershell
   $env:AGROCARE_SECRET_KEY = "replace-with-a-long-random-secret"
   ```

7. (Optional) Configure an admin account before the first run:

   ```powershell
   $env:ADMIN_EMAIL = "admin@example.com"
   $env:ADMIN_PASSWORD = "use-a-unique-long-password"
   ```

   The admin is created only when both variables are set and the email does not already exist. For a demo, use a separate admin email and password. Do not publish credentials.

8. Start the app:

   ```powershell
   python app.py
   ```

9. Open `http://127.0.0.1:5000` in your browser.

## Project structure

```text
AgroCare_OpenSource/
├── app.py
├── requirements.txt
├── README.md
├── database/              # SQLite database is created here
├── static/
│   ├── css/style.css
│   └── uploads/            # uploaded photos
└── templates/
    ├── base.html
    ├── index.html
    ├── register.html
    ├── login.html
    ├── dashboard.html
    ├── diseases.html
    ├── disease_detail.html
    ├── upload.html
    ├── soil.html
    ├── pesticide.html
    └── admin.html
```

## Open-source licence
MIT License. See `LICENSE`.

## Safety and accuracy
Disease entries are educational examples, not an exhaustive crop-health database. Similar symptoms can have different causes. Confirm diagnoses and treatment decisions with the local agriculture department, Krishi Vigyan Kendra (KVK), or a qualified agronomist. Pesticide products and registrations vary by crop, pest, location and date; this starter intentionally does not prescribe chemical names or dosages.
