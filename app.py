from flask import Flask, request, Response, jsonify
from twilio.twiml.voice_response import VoiceResponse, Gather
from twilio.rest import Client
from dotenv import load_dotenv
from conversation_logic import get_message # Assuming this returns the question for a given stage/index
from database import save_call_log, get_all_calls # Assuming these functions exist
import os, datetime

# ---------------------------
# Load environment variables
# ---------------------------
load_dotenv()

app = Flask(__name__)

ACCOUNT_SID = os.getenv("TWILIO_ACCOUNT_SID")
AUTH_TOKEN = os.getenv("TWILIO_AUTH_TOKEN")
TWILIO_NUMBER = os.getenv("TWILIO_PHONE_NUMBER")

# Twilio client
client = Client(ACCOUNT_SID, AUTH_TOKEN)

# Track conversation states
user_states = {}

# ---------------------------
# Home route
# ---------------------------
@app.route('/')
def home():
    return "✅ AI Voice HR Outbound Assistant is running!"

# ---------------------------
# Outbound call trigger
# ---------------------------
@app.route('/make_call', methods=['POST'])
def make_call():
    data = request.get_json()
    to_number = data.get("to")

    if not to_number:
        return jsonify({"error": "Recipient number missing"}), 400

    voice_url = f"{request.url_root}outbound_voice"
    status_url = f"{request.url_root}call_status"

    call = client.calls.create(
        to=to_number,
        from_=TWILIO_NUMBER,
        url=voice_url,
        status_callback=status_url,
        status_callback_event=['completed'],
        status_callback_method='POST'
    )

    return jsonify({
        "message": "📞 Outbound call initiated",
        "sid": call.sid
    })

# ---------------------------
# Outbound voice conversation
# ---------------------------
@app.route('/outbound_voice', methods=['GET', 'POST'])
def outbound_voice():
    from_number = request.values.get("To")

    # Initialize user state
    if from_number not in user_states:
        # Initialize retries to -1 so the first message (stage 0) doesn't log as a retry
        user_states[from_number] = {"stage": 0, "responses": [], "retries": -1}

    state = user_states[from_number]
    stage = state["stage"]
    retries = state["retries"]

    speech_result = request.values.get("SpeechResult")
    resp = VoiceResponse()

    total_questions = 6
    # Set a practical maximum number of times to repeat the question before hanging up
    max_total_attempts = 4

    # 1. Handle user response (SpeechResult is present)
    if speech_result:
        # Log AI + user conversation
        print(f"🤖 AI ({stage}): {get_message(stage)}")
        print(f"💬 User ({from_number}): {speech_result}")

        state["responses"].append(speech_result)
        stage += 1
        state["stage"] = stage
        state["retries"] = -1 # Reset retries for the next question

    # 2. Conversation finished (or moved to the next stage due to a response)
    if stage >= total_questions:
        # Print all conversation in terminal
        for i, ans in enumerate(state["responses"]):
            print(f"🤖 AI Question {i}: {get_message(i)}")
            print(f"💬 User Answer {i}: {ans}")

        # Ensure all questions have a logged response or an empty string if skipped
        # Note: In the revised logic, a blank response is *not* logged, so only completed answers are saved.
        save_call_log({
            "caller": from_number,
            "responses": state["responses"],
            "summary": " | ".join(state["responses"]),
            "timestamp": datetime.datetime.now()
        })
        resp.say("Thank you for your time. Goodbye!", voice="alice")
        resp.hangup()
        user_states.pop(from_number, None)
        return Response(str(resp), mimetype="text/xml")

    # 3. Handle NO user response (SpeechResult is NOT present)
    elif not speech_result:
        state["retries"] += 1
        retries = state["retries"] # Update retries variable

        # Check if the max attempts have been reached (Initial attempt + N retries)
        if retries >= max_total_attempts:
            print(f"❌ Max attempts reached for question {stage}. Hanging up.")
            # Optionally, you could log an empty response and move to the next question/hangup
            # For this version, we'll just hang up the call.
            resp.say("I was unable to understand your response after multiple attempts. Goodbye.", voice="alice")
            resp.hangup()
            user_states.pop(from_number, None)
            return Response(str(resp), mimetype="text/xml")

        # Repeat the current question
        message = get_message(stage)
        log_message = f"🤖 AI ({from_number}): {message}"
        if retries > 0:
            log_message += f" [Repeat {retries}]"
        
        print(log_message)
        
        # Twilio Gather verb setup
        gather = Gather(input="speech", action="/outbound_voice", method="POST", timeout=5, speech_timeout="auto")
        
        # Include an acknowledgement only on repeat attempts (retries > 0)
        if retries > 0:
            gather.say("I didn't quite catch that. Could you please repeat your answer?", voice="alice")
        
        gather.say(message, voice="alice")
        resp.append(gather)
        return Response(str(resp), mimetype="text/xml")
    
    # 4. Ask the next question (only if stage was incremented due to a response in section 1)
    if stage < total_questions:
        message = get_message(stage)
        print(f"🤖 AI ({from_number}): {message}")
        
        gather = Gather(input="speech", action="/outbound_voice", method="POST", timeout=5, speech_timeout="auto")
        gather.say(message, voice="alice")
        resp.append(gather)
        return Response(str(resp), mimetype="text/xml")
    
    # Fallback (Should ideally not be reached)
    resp.say("Something unexpected happened. Goodbye.", voice="alice")
    resp.hangup()
    return Response(str(resp), mimetype="text/xml")

# ---------------------------
# Call status callback
# ---------------------------
@app.route('/call_status', methods=['GET', 'POST'])
def call_status():
    data = request.values
    from_number = data.get("To")

    if from_number in user_states:
        state = user_states.pop(from_number)
        # Note: If the call is ended unexpectedly, save what we have
        save_call_log({
            "caller": from_number,
            "responses": state["responses"],
            "summary": " | ".join(state["responses"]),
            "timestamp": datetime.datetime.now()
        })
        print(f"💾 Call ended for {from_number}, log saved (via call_status).")

    return '', 204

# ---------------------------
# View call summaries
# ---------------------------
@app.route('/summary', methods=['GET'])
def summary():
    logs = get_all_calls()
    results = []
    for log in logs:
        results.append({
            "caller": log.get("caller"),
            "summary": log.get("summary"),
            "timestamp": str(log.get("timestamp"))
        })
    return jsonify(results)

# ---------------------------
# Run Flask
# ---------------------------
if __name__ == "__main__":
    # Note: For production use with Twilio, you must use a public URL (like one provided by ngrok)
    app.run(host="0.0.0.0", port=5000)