# AI-Powered Voice HR Agent

This project is a prototype AI-powered outbound calling agent that can interact with HR representatives, ask job-related questions, collect responses, and store the conversation data in MongoDB. The system uses Twilio for voice calls and OpenAI's APIs for speech-to-text (STT) and text-to-speech (TTS).

---

## Features

- **Voice Interaction**
  - Real-time AI-generated voice questions (TTS)
  - Converts user responses to text (STT)
  

- ** Conversation Logic**
  - Greets the HR representative
  - Asks job-related questions
  - Collects responses and stores them in a structured database
  - Ends the conversation politely

- **Calling Functionality**
  - Outbound calls via Twilio
  - Records user responses for processing

- **Data Management**
  - Stores call summaries, transcripts, and responses in MongoDB Atlas
  - Provides a `/summary` endpoint to view all call interactions

---

## Requirements

- Python 3.10+
- Twilio account & phone number
- OpenAI API key (for TTS and STT)
- MongoDB Atlas account
- Ngrok (for public URL during development/testing)

---

## Installation

1. Clone the repository:
   ```bash
   git clone <your-repo-url>
   cd ai_voice_hr

## Create a virtual environment and activate it:##

python -m venv venv
source venv/bin/activate   # Linux/Mac
venv\Scripts\activate      # Windows


## Install required packages: ##

pip install -r requirements.txt


## Create a .env file in the project root: ##

TWILIO_ACCOUNT_SID=your_twilio_sid
TWILIO_AUTH_TOKEN=your_twilio_auth_token
TWILIO_PHONE_NUMBER=+1XXXXXXXXXX
MONGO_URI=your_mongodb_uri
OPENAI_API_KEY=your_openai_api_key

## Running the Application ##

Start the Flask server:

python app.py


## Expose your local server using ngrok: ##

ngrok http 5000

## process for Calling ##
Invoke-WebRequest -Uri "https://inferoanterior-resumptively-owen.ngrok-free.dev/make_call" `
  -Method POST `
  -Headers @{ "Content-Type" = "application/json" } `
  -Body '{"to": "Your phone number"}