# Agent setup: placeholders only

No secret values are in this file. Each agent fills in its own values in its own environment,
never in a file, a commit or a chat message.

## Variables each agent needs

| Variable | What it is | Where to create it | Scope |
|---|---|---|---|
| `GCP_PROJECT_ID` | Google Cloud project ID | Google Cloud console, project selector | Name only, not a secret |
| `GOOGLE_CLOUD_LOCATION` | Region for Vertex AI calls | Choose one region you use | Name only |
| `GEMINI_MODEL_ID` | Model ID to call | Agent Studio model list | Confirm it's live before use |
| `GEMINI_API_KEY` | Gemini API key (only if not using gcloud login) | AI Studio, your own account | Gemini API only |
| `GITHUB_TOKEN` | GitHub token for pushing the kit | GitHub settings, fine-grained token | Repo `mahabharat` only, contents read/write |

## Where each value lives

- **Your machine:** use `gcloud auth application-default login` once. Nothing to store.
- **Cloud or agent machine:** load values from your password manager or Secret Manager, as environment variables.
- **Never:** in a file in this repo, in a commit, in a chat message, or in a screenshot.

## Rules

- The org policy blocks service-account JSON keys. Don't create one.
- Give each token the smallest scope and a budget cap.
- If a value is ever pasted in a chat or file, revoke it and create a new one.
- The Hugging Face token pasted earlier must be revoked.

## Check command (prints only names, never values)

Each agent runs one check, then reports the output:

```
echo "project: ${GCP_PROJECT_ID:-unset}"
echo "location: ${GOOGLE_CLOUD_LOCATION:-unset}"
echo "model: ${GEMINI_MODEL_ID:-unset}"
```

The agent reports "set" or "unset" for each variable. It doesn't print the values.

## Budget

- Set a budget alert on the Google Cloud project before the first call.
- Cap calls per run. Stop any GPU VM after use.
