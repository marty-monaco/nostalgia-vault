# The Vault CMS — Flask on Cloud Run

## Local run and test

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
export GEMINI_API_KEY="your-key"
python app.py
```

Open `http://localhost:8080`. Run the test suite with `pytest -q`.

## Google Cloud target

- Project: `thevault-pilot-api`
- Region: `us-central1`
- Cloud Run service: `flask-app`
- Artifact Registry repository: `flask-repo`

Enable APIs and create the image repository once:

```bash
gcloud config set project thevault-pilot-api
gcloud services enable run.googleapis.com artifactregistry.googleapis.com cloudbuild.googleapis.com secretmanager.googleapis.com

gcloud artifacts repositories create flask-repo \
  --repository-format=docker \
  --location=us-central1 \
  --project=thevault-pilot-api
```

Create a Gemini API key secret and grant the **Cloud Run runtime service account**
Secret Manager Secret Accessor access to it. Do not commit credentials.

```bash
printf '%s' 'YOUR_GEMINI_API_KEY' | \
  gcloud secrets create gemini-api-key --data-file=-

gcloud run services update flask-app \
  --project=thevault-pilot-api \
  --region=us-central1 \
  --update-secrets=GEMINI_API_KEY=gemini-api-key:latest
```

For the first deployment, submit the build:

```bash
gcloud builds submit --project=thevault-pilot-api --config=cloudbuild.yaml .
```

For automatic deploys, connect this GitHub repository in **Google Cloud Console →
Cloud Build → Triggers**, select branch `google-cloud-deployment`, and use
`cloudbuild.yaml`. Ensure the Cloud Build service account can write to Artifact
Registry and deploy to Cloud Run.

The service is deployed with unauthenticated access in this example. Because
its API can invoke Gemini using your credentials, add authentication and
rate-limiting before exposing it publicly to students or the internet.
