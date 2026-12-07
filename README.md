
# Smart Restaurant AI Assistant

An intelligent restaurant assistant developed using
Python, Streamlit, Groq LLM and Google Sheets.

## Features

- Real-time restaurant menu and prices
- Live food availability
- Budget-based meal recommendations
- Conversational order preparation
- Customer order confirmation
- Automatic inventory deduction
- Order status tracking
- English, Urdu and Roman Urdu support
- Customer information validation
- Automated software testing

## Technology Stack

- Python 3.12
- Streamlit
- Groq API
- GPT-OSS-20B
- Google Sheets API
- Gspread
- Pytest

## Installation

Create a virtual environment and install dependencies:

    pip install -r requirements.txt

Copy .env.example to .env and configure your
Groq API key and Google Spreadsheet ID.

Configure Google service account credentials
in config/credentials.json.

## Run Application

    python -m streamlit run app.py

## Automated Testing

    python -m pytest tests/ -v

32 automated tests passed during local development.

## Database

The Google Spreadsheet contains three worksheets:

- Menu
- Inventory
- Orders

## Security

API keys and Google credentials must never be
committed to GitHub.

## Project Status

Functional demonstration prototype.

Production deployment requires stronger customer
authentication, abuse prevention, persistent
duplicate-order protection and database concurrency
controls.
