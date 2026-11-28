import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

test_cases = [
    ("Sinhala", "ඔයාලගේ mobile accessories තියෙනවද?"),
    ("Tamil", "உங்களிடம் mobile accessories உள்ளதா?"),
    ("English", "Do you have mobile accessories?")
]


@pytest.mark.parametrize("language, question", test_cases)
def test_multilingual_ai_response(language, question):
    response = client.post(
        "/api/ai/chat",
        json={"prompt": question}
    )

    assert response.status_code == 200, (
        f"{language} API request failed: {response.text}"
    )

    data = response.json()

    assert data.get("response", "").strip(), (
        f"{language} AI response is empty."
    )

    print(f"\n{language} response:")
    print(data["response"])
