import os
import requests
from flask import Flask, request, jsonify

app = Flask(__name__)

TELNYX_API_KEY = os.environ["TELNYX_API_KEY"]

HEADERS = {
    "Authorization": f"Bearer {TELNYX_API_KEY}",
    "Content-Type": "application/json"
}

def telnyx_action(call_id, action, payload=None):
    url = f"https://api.telnyx.com/v2/calls/{call_id}/actions/{action}"
    requests.post(url, headers=HEADERS, json=payload or {}, timeout=10)

@app.post("/telnyx")
def telnyx_webhook():
    event = request.json
    event_type = event["data"]["event_type"]
    payload = event["data"]["payload"]
    call_id = payload["call_control_id"]

    if event_type == "call.initiated":
        telnyx_action(call_id, "speak", {
            "payload": "Thanks for calling. This is the automated receptionist. How can I help you?",
            "voice": "female",
            "language": "en-US"
        })
        telnyx_action(call_id, "gather", {
            "input": ["speech"],
            "language": "en-US"
        })

    if event_type == "call.transcription":
        text = payload.get("transcription", "")
        telnyx_action(call_id, "speak", {
            "payload": f"I heard: {text}. Goodbye.",
            "voice": "female",
            "language": "en-US"
        })
        telnyx_action(call_id, "hangup")

    return jsonify({"ok": True})

@app.get("/")
def health():
    return "OK", 200
