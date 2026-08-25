# Contact Enrichment & LinkedIn Finder

An automated contact enrichment system that takes contact records from CSV or Excel files and enriches them with publicly available professional information.

The app includes a FastAPI backend, a static dashboard frontend, and a LinkedIn enrichment runner powered by the existing `linkedin_finder.py` workflow.

## Features

- Import contacts from CSV or Excel files
- Search for LinkedIn profiles
- LinkedIn profile URL extraction
- LinkedIn name verification
- Profile mismatch detection
- Automatic flagging of mismatching profiles
- Current organization extraction
- City and location extraction
- Professional background generation
- Department classification
- Department bucket classification
- Sub-function classification
- Local context generation
- Confidence scoring
- CSV-based output
- Dashboard for viewing enriched records
- LLM-based enrichment using OpenRouter
- API-based LinkedIn data extraction
- Environment variable based API key management

## Project Structure

```text
Contact_Enrichment/
├── app.py
├── linkedin_finder.py
├── requirements.txt
├── requirements_frontend.txt
├── project-report.txt
├── .env.example
├── enrichment_app/
│   ├── config.py
│   ├── logging_config.py
│   ├── results.py
│   ├── routes.py
│   ├── runner.py
│   └── verification.py
├── frontend/
│   ├── index.html
│   ├── script.js
│   └── style.css
├── tests/
│   ├── test_results.py
│   └── test_verification.py
└── uploads/
```

## Installation

Create and activate a virtual environment.

Windows:

```powershell
python -m venv venv
venv\Scripts\activate
```

Linux / macOS:

```bash
python3 -m venv venv
source venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

## Configuration

Create a `.env` file in the project root. Use `.env.example` as the starting point.

```env
SERPER_API_KEY=your_serper_api_key
APIFY_API_TOKEN=your_apify_api_token
APIFY_ACTOR_ID=anchor~linkedin-profile-enrichment
OPENROUTER_API_KEY=your_openrouter_api_key
OPENROUTER_MODEL=google/gemini-2.5-flash
```

The backend keeps the previous default filenames:

```env
ENRICHMENT_INPUT_FILE=SPS-BMS1.xlsx
ENRICHMENT_OUTPUT_FILE=output.csv
```

You can override those values in `.env` or when running `linkedin_finder.py` directly.

## Running The App

Start the FastAPI application:

```bash
python app.py
```

The dashboard is served at:

```text
http://127.0.0.1:8000/
```

## Running The Enrichment Script Directly

Default behavior:

```bash
python linkedin_finder.py
```

Explicit input and output:

```bash
python linkedin_finder.py path/to/input.xlsx --output path/to/output.csv
```

## API

```text
GET  /
POST /upload
POST /start
GET  /results
GET  /download
```

`GET /results` returns:

```json
{
  "success": true,
  "count": 100,
  "data": []
}
```

## Output

The enriched records are written to `output.csv` by default. Example output fields:

```text
Name
Title
Email
Organization
LinkedIn URL
City
Full Location
Current Organization
Background
Department
Department Bucket
Sub Function
Local Context
Confidence
Flag
Flag Reason
```

## LinkedIn Profile Verification

The system includes an identity verification layer to reduce incorrect LinkedIn profile assignments.

Correct profile:

```text
Name: Zane Talton
LinkedIn: https://www.linkedin.com/in/zane-talton
Flag: NO
```

Incorrect profile:

```text
Name: Zane Talton
LinkedIn: https://www.linkedin.com/in/xavier-talton
Flag: YES
Flag Reason: mismatching profile
```

## Tests

Run the test suite with:

```bash
python -m unittest discover -s tests
```

## Security

Never commit your `.env` file or generated data files. API credentials are loaded from environment variables instead of being hard-coded into source code.

## Disclaimer

This project is intended for legitimate research and contact enrichment purposes using publicly available information and authorized APIs. Users are responsible for complying with the terms of service, privacy laws, data protection regulations, and applicable policies of the platforms and services they use.
