"""FastAPI text and TwiML simulation endpoints."""
from fastapi import FastAPI, Request, Response, HTTPException
from pydantic import BaseModel, Field
from urllib.parse import parse_qs
from xml.etree.ElementTree import Element, SubElement, tostring
from voice_core import respond, WELCOME
from logging_store import record_event
import os
import logging

app = FastAPI(title="Senior-services assistant demo", version="1.0.0")
logger = logging.getLogger(__name__)

class Question(BaseModel):
    text: str = Field(max_length=1000)

def log(intent):
    try:
        record_event(intent)
    except Exception:
        # No credentials, transcripts or caller information are logged.
        logger.warning("Optional event logging unavailable")

def twiml(message, close=False):
    root = Element("Response")
    if close:
        SubElement(root, "Say").text = message
        SubElement(root, "Hangup")
    else:
        gather = SubElement(root, "Gather", input="speech", action="/ask_question",
                            method="POST", timeout="8", actionOnEmptyResult="true",
                            speechTimeout="auto")
        SubElement(gather, "Say").text = message + " What would you like to ask?"
        SubElement(root, "Redirect", method="POST").text = "/voice"
    return Response(tostring(root, encoding="utf-8", xml_declaration=True),
                    media_type="application/xml")

@app.get("/health")
def health():
    return {"status": "ok", "mode": "offline-demo"}

@app.get("/")
def index():
    return {"name": app.title, "welcome": WELCOME, "docs": "/docs"}

@app.post("/ask")
def ask(question: Question):
    reply = respond(question.text)
    log(reply.intent)
    return reply.as_dict()

@app.post("/voice")
def voice():
    log("welcome")
    return twiml(WELCOME)

@app.post("/ask_question")
async def ask_question(request: Request):
    # Parse only the speech field; discard caller metadata and never persist it.
    if request.headers.get("content-type", "").split(";")[0] != "application/x-www-form-urlencoded":
        raise HTTPException(415, "Expected form-encoded speech input")
    body = await request.body()
    if len(body) > 8192:
        raise HTTPException(413, "Form too large")
    try:
        speech = parse_qs(body.decode("utf-8"), max_num_fields=32).get("SpeechResult", [""])[0]
    except (UnicodeError, ValueError):
        raise HTTPException(400, "Malformed form")
    if len(speech) > 1000:
        raise HTTPException(422, "Speech input too long")
    reply = respond(speech)
    log(reply.intent)
    return twiml(reply.message, reply.close)

@app.post("/end_call")
def end_call():
    log("end")
    return twiml("Thank you for trying the senior-services demo. Goodbye.", close=True)
