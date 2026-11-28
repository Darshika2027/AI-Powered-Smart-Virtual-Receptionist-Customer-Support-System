# System Architecture – Methmi Mobile AI Call Automation

## 1. System Overview

The Methmi Mobile AI Call Automation system is designed to automatically answer incoming customer calls to the existing business phone number and provide AI-powered voice support.

## 2. Main System Components

| Component | Technology | Responsibility |
|---|---|---|
| Telephony | Asterisk | Receive, answer and route incoming calls |
| Backend | Python and FastAPI | Manage voice-agent operations |
| Speech Recognition | Whisper | Convert customer speech into text |
| AI Model | Ollama and Gemma 3:1B | Understand questions and generate responses |
| Text-to-Speech | Piper TTS | Convert AI responses into voice |
| Database | PostgreSQL | Store call records and customer requests |
| Notification | SMTP Email | Send notifications to employees |

## 3. Incoming Call Workflow

1. Customer calls the existing business phone number.
2. The SIP provider connects the call to Asterisk.
3. Asterisk answers and routes the incoming call.
4. The Python voice agent receives customer audio.
5. Whisper converts customer speech into text.
6. Gemma 3:1B generates an appropriate response.
7. Piper TTS converts the response into speech.
8. Asterisk plays the AI-generated voice response to the customer.
9. Call details and summaries are stored in PostgreSQL.
10. Employee notifications are sent when follow-up is required.

## 4. System Architecture Flow

Customer
    |
    v
Existing Business Phone Number
    |
    v
SIP Provider
    |
    v
Asterisk PBX
    |
    v
Python + FastAPI Voice Agent
    |
    +---- Whisper (Speech-to-Text)
    |
    +---- Ollama + Gemma 3:1B (AI Response)
    |
    +---- Piper TTS (Text-to-Speech)
    |
    v
Asterisk PBX
    |
    v
Customer receives AI voice response

Backend Data Integrations:

Python + FastAPI
    |
    +---- PostgreSQL (Call and Customer Records)
    |
    +---- SMTP Email (Employee Notifications)

## 5. Database Management

PostgreSQL is used to store call records, customer information, inquiry details and call summaries.

## 6. External Integrations

- SIP provider for public telephone connectivity.
- SMTP provider for employee email notifications.

## 7. Architecture Considerations

- AI processing is intended to run locally.
- Public telephone connectivity may involve provider charges.
- Sinhala speech recognition and voice generation require testing.
- Concurrent call capacity depends on available hardware.
- Asterisk and Python audio integration requires implementation and testing.

## 8. Architecture Status

High-level system architecture has been designed.
Detailed integration and implementation testing are pending.
