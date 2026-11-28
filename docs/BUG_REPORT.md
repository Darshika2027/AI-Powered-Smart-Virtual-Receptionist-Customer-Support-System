# Methmi Mobile AI Call Automation
# QA Bug Report Register

**Project:** Methmi Mobile AI Call Automation  
**Report Date:** 2026-11-28  
**Testing Area:** AI Voice Processing - Text-to-Speech (TTS)  
**Environment:** Windows PowerShell, Python .venv-whisper

---

## Bug Summary

| Bug ID | Bug Title | Severity | Priority | Status |
|---|---|---|---|---|
| METHMI-001 | Sinhala and Tamil text displays incorrectly in PowerShell output | Low | P3 | Needs Retesting |

---

## METHMI-001 - Sinhala and Tamil Console Text Encoding Issue

**Module:** Text-to-Speech (Piper TTS)  
**Severity:** Low  
**Priority:** P3 - Normal  
**Status:** Needs Retesting  
**Type:** Display / Encoding Issue

### Description
When generating Sinhala and Tamil TTS samples, the text displayed in the PowerShell terminal appeared with incorrect characters (mojibake).

The WAV audio files were generated successfully. Therefore, this report concerns terminal text display and does not confirm an audio-generation failure.

### Preconditions
- Python virtual environment `.venv-whisper` is available.
- Piper TTS is installed.
- Sinhala and Tamil voice models are available.
- TTS sample generation script is available.

### Steps to Reproduce
1. Open PowerShell in the project root directory.
2. Activate or use the `.venv-whisper` Python environment.
3. Run the TTS sample generation script:

   `.\.venv-whisper\Scripts\python.exe .\scripts\generate_tts_samples.py`

4. Observe the Sinhala and Tamil text displayed in the terminal.
5. Check whether the WAV sample files are generated.

### Expected Result
- Sinhala and Tamil text should display correctly in the PowerShell terminal.
- TTS sample WAV files should be generated successfully.

### Actual Result
- Sinhala and Tamil terminal text appeared with incorrect characters.
- WAV sample files were generated successfully.

### Impact
- Makes terminal output difficult to read and verify.
- Does not establish that the generated speech audio is incorrect.
- May affect debugging and language-related output verification.

### Evidence
Previously observed during TTS sample generation.

Audio sample files:
- `outputs/tts_samples/sample_si.wav`
- `outputs/tts_samples/sample_ta.wav`

These files are local generated outputs and are not committed to GitHub.

### Recommended Retest
1. Set the PowerShell output encoding to UTF-8.
2. Run the TTS sample generation script again.
3. Check whether Sinhala and Tamil text displays correctly.
4. Listen to both generated WAV files.
5. Record the new test result.

### Resolution
Not confirmed yet. Keep this issue open until it has been retested.

---

## Future Bug Report Template

Use this template whenever a new defect is discovered.

### Bug ID - Bug Title

- **Module:**
- **Reported By:**
- **Reported Date:**
- **Environment:**
- **Severity:** Critical / High / Medium / Low
- **Priority:** P1 / P2 / P3 / P4
- **Status:** New / Open / In Progress / Fixed / Retest / Closed

**Description:**

Explain the problem clearly.

**Preconditions:**

Mention anything required before testing.

**Steps to Reproduce:**
1.
2.
3.

**Expected Result:**

What should happen?

**Actual Result:**

What actually happened?

**Impact:**

How does this affect the user or system?

**Evidence:**

Screenshots, logs, recordings or other evidence.

**Resolution / Retest Result:**

Record the developer fix and QA verification result.

---

## QA Reporting Guidelines

- Report only defects that can be reproduced or supported by evidence.
- Do not classify every warning as a bug.
- Severity describes the impact of a defect.
- Priority describes how urgently it should be fixed.
- A bug is not Closed just because a developer says it is fixed.
- Retest the defect before closing it.
- Record the actual test environment and evidence.
