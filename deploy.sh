#!/bin/bash
set -e

SERVICE_NAME="google-form-questionaires-bigquery"
REGION="asia-southeast1"
PROJECT_ID="drpong-cdp"
DATASET="dev_google_form_questionnaires"
SERVICE_ACCOUNT="appscript-bigquery-datapipelin@${PROJECT_ID}.iam.gserviceaccount.com"

echo "🔹 Setting project"
gcloud config set project ${PROJECT_ID}

echo "🚀 Deploying to Cloud Run"


gcloud run deploy $SERVICE_NAME \
  --source . \
  --platform managed \
  --region $REGION \
  --no-allow-unauthenticated \
  --memory 1Gi \
  --cpu 1 \
  --timeout 300 \
  --set-env-vars "PROJECT_ID=$PROJECT_ID, DATASET=$DATASET" \
  --set-secrets API_SECRET=google-form-bigquery-auth:latest
  
echo "✅ Cloud Run deployed"