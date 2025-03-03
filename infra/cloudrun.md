# Deploy to Cloud Run (example)

```bash
gcloud auth login
gcloud config set project YOUR_PROJECT_ID

gcloud builds submit --tag gcr.io/YOUR_PROJECT_ID/ai-doc-assistant
gcloud run deploy ai-doc-assistant \
  --image gcr.io/YOUR_PROJECT_ID/ai-doc-assistant \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated \
  --set-env-vars OPENAI_API_KEY=YOUR_KEY
```
