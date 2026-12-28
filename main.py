import os
from typing import Any

from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from huggingface_hub import InferenceClient
from pydantic import BaseModel, Field

APP_TITLE = "Amharic Hate Speech Classifier"
MODEL_ID = os.getenv("HF_MODEL", "uhhlt/amharic-hate-speech")
HF_TOKEN = os.getenv("HF_TOKEN")

app = FastAPI(
    title=APP_TITLE,
    description="Research demonstration API for Amharic text classification.",
    version="0.1.0",
)


class ClassificationRequest(BaseModel):
    text: str = Field(min_length=1, max_length=4000, description="Amharic text to classify")


class ClassificationResponse(BaseModel):
    model: str
    label: str
    score: float
    note: str


@app.get("/", response_class=HTMLResponse)
def home() -> str:
    return """<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Amharic Hate Speech Classifier</title>
  <style>
    body { font-family: system-ui, sans-serif; max-width: 760px; margin: 48px auto; padding: 0 20px; line-height: 1.5; }
    textarea { box-sizing: border-box; width: 100%; min-height: 150px; padding: 12px; font: inherit; }
    button { margin-top: 12px; padding: 10px 18px; cursor: pointer; }
    pre { white-space: pre-wrap; background: #f3f4f6; padding: 14px; border-radius: 8px; }
    .note { color: #555; font-size: .92rem; }
  </style>
</head>
<body>
  <h1>Amharic Hate Speech Classifier</h1>
  <p>Enter Amharic text to receive a model prediction.</p>
  <textarea id="text" placeholder="አማርኛ ጽሑፍ እዚህ ያስገቡ..."></textarea>
  <button id="submit">Classify text</button>
  <h2>Result</h2>
  <pre id="result">No prediction yet.</pre>
  <p class="note">Research demonstration only. Predictions can be wrong and must not be used as the sole basis for moderation or decisions about people.</p>
  <script>
    const button = document.getElementById("submit");
    button.addEventListener("click", async () => {
      const text = document.getElementById("text").value.trim();
      const result = document.getElementById("result");
      if (!text) { result.textContent = "Please enter some text."; return; }
      button.disabled = true;
      result.textContent = "Classifying…";
      try {
        const response = await fetch("/classify", {
          method: "POST",
          headers: {"Content-Type": "application/json"},
          body: JSON.stringify({text})
        });
        const data = await response.json();
        if (!response.ok) throw new Error(data.detail || "Classification failed");
        result.textContent = JSON.stringify(data, null, 2);
      } catch (error) {
        result.textContent = error.message;
      } finally {
        button.disabled = false;
      }
    });
  </script>
</body>
</html>"""


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "model": MODEL_ID}


@app.post("/classify", response_model=ClassificationResponse)
def classify(request: ClassificationRequest) -> dict[str, Any]:
    if not HF_TOKEN:
        raise HTTPException(
            status_code=503,
            detail="HF_TOKEN is not configured. Add a Hugging Face access token as a Render secret.",
        )

    try:
        client = InferenceClient(model=MODEL_ID, token=HF_TOKEN)
        predictions = client.text_classification(request.text)
        if not predictions:
            raise HTTPException(status_code=502, detail="The model returned no predictions.")

        best = max(predictions, key=lambda item: float(item.score))
        return {
            "model": MODEL_ID,
            "label": str(best.label),
            "score": float(best.score),
            "note": "Model output is a research prediction, not a definitive judgment.",
        }
    except HTTPException:
        raise
    except Exception as exc:
        # Avoid returning credentials or full upstream request details to callers.
        raise HTTPException(
            status_code=502,
            detail=f"Model inference failed ({type(exc).__name__}). Check Hugging Face provider access and service logs.",
        ) from exc
