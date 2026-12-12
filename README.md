# Lecture Voice Notes AI

An AI-powered Streamlit application that converts lecture audio recordings into structured, easy-to-understand study materials.

## Features

- **Audio Upload:** Upload lecture recordings in MP3, WAV, M4A, MPEG, MPGA and WEBM formats.
- **Speech-to-Text Transcription:** Convert lecture audio into text using OpenAI Whisper.
- **AI-Generated Summaries:** Generate concise summaries of lecture content.
- **Structured Lecture Notes:** Organize lecture information into readable sections.
- **Quiz Generation:** Create quiz questions to test understanding.
- **Learning Recommendations:** Generate recommendations based on lecture content.
- **PDF Export:** Download generated lecture materials as PDF files.
- **Lecture History:** Save, open and delete previously processed lectures.
- **Interactive Dashboard:** Access lecture materials through a user-friendly Streamlit interface.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| Streamlit | Web application interface |
| OpenAI Whisper | Audio transcription |
| FFmpeg | Audio processing |
| AI / NLP | Lecture content generation |
| ReportLab | PDF generation |
| JSON | Lecture history storage |

## Project Structure

```text
Lecture-Voice-Notes/
│
├── app.py
├── history.json
├── requirements.txt
├── packages.txt
├── README.md
│
├── modules/
│   ├── __init__.py
│   ├── transcription.py
│   ├── summarization.py
│   ├── pdf_generator.py
│   ├── quiz_generator.py
│   └── recommendations.py
│
└── utils/
    ├── __init__.py
    └── helpers.py
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/Farheen867/Lecture-Voice-Notes.git
```

### 2. Navigate to the project directory

```bash
cd Lecture-Voice-Notes/Lecture-Voice-Notes
```

### 3. Create a virtual environment

```bash
python -m venv .venv
```

### 4. Activate the virtual environment

Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

### 5. Install dependencies

```bash
pip install -r requirements.txt
```

Install FFmpeg separately if it is not already installed on your system.

### 6. Run the application

```bash
python -m streamlit run app.py
```

The application will open in your browser.

## How to Use

1. Open the Lecture Voice Notes AI application.
2. Navigate to the Dashboard.
3. Upload an audio recording of your lecture.
4. Click **Generate Lecture Materials**.
5. Wait for transcription and content generation.
6. Explore the generated summary, notes, quiz and recommendations.
7. Download your lecture materials as a PDF.
8. Visit My Lectures to access previously saved lectures.

## Deployment

The application can be deployed using Streamlit Community Cloud.

Configure the deployment with:

- Repository: `Farheen867/Lecture-Voice-Notes`
- Branch: `main`
- Main file path: `Lecture-Voice-Notes/app.py`

Ensure that `requirements.txt` and `packages.txt` are available in the project directory.

## Future Improvements

- Faster audio transcription.
- Support for additional languages.
- Improved note organization.
- More interactive quizzes.
- Enhanced PDF formatting.
- Cloud-based lecture history storage.

## Author

**Farheen Tak**

Lecture Voice Notes AI – Making lecture revision easier with Artificial Intelligence.
