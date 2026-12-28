# Render deployment preparation

This branch adds a minimal FastAPI interface around the Hugging Face model
`uhhlt/amharic-hate-speech`. The model is called through
`huggingface_hub.InferenceClient`; it is not downloaded into the Render
web-service container.

## Local run

```bash
python -m venv .venv
# Windows PowerShell:
.venv\Scripts\Activate.ps1
# macOS/Linux:
# source .venv/bin/activate

pip install -r requirements.txt
$env:HF_TOKEN="YOUR_HUGGING_FACE_TOKEN"  # PowerShell
uvicorn main:app --reload
```

Open http://127.0.0.1:8000 and http://127.0.0.1:8000/docs.

## Render settings

The root-level `render.yaml` proposes a Python web service in Singapore,
on the Free plan, with `/health` as its health check. It defines
`HF_TOKEN` as a secret input (`sync: false`); set the token in Render
when creating the service. Do not commit the token to Git.

## Important model/inference checks

- The model card documents text-classification use with
  `uhhlt/amharic-hate-speech` and reports evaluation accuracy 0.7373 and
  F1 0.7180 on its evaluation set. These are not guarantees of real-world
  performance.
- Inference is delegated to a Hugging Face Inference Provider. Confirm that
  this model is currently supported by an available provider and review its
  usage pricing before making requests. A Hugging Face token alone does not
  guarantee free inference.
- Render Free has 512 MB RAM and spins down after inactivity. This app keeps
  the large transformer model off the Render instance, but requests still
  depend on Hugging Face provider availability, latency, quotas, and charges.
- The existing repository training scripts are research scripts, not a web
  application. They are intentionally not launched by this service.
- The repository includes dataset files and model-training notebooks. The
  service does not need to load the dataset at runtime.

## Deployment status

This is a preparation branch only. No Render service has been created and
no deployment or paid resource has been started.
