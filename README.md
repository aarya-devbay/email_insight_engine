# InfoJoy Email AI 

## What works
- Prospect context input
- Sample email/thread cleaning and lightweight intent/pain-term analysis
- Retrieval of similar sample emails (TF-IDF)
- Sales email generation
- Draft evaluation (word count, fact usage, CTA, clarity and subject heuristics)
- Manual editing and demo approval; nothing is sent

## Run locally
```bash
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```
Open the local URL printed by Streamlit (normally http://localhost:8501).

## Connect a cloud GPU model
The app supports an OpenAI-compatible `/v1/chat/completions` endpoint, such as a vLLM server.
1. Copy `.env.example` to `.env`.
2. Set `LLM_BASE_URL` to your GPU server's base URL ending in `/v1`.
3. Set `LLM_MODEL` to the model name served by that endpoint.
4. Set `LLM_API_KEY` if your endpoint requires one.
5. Restart Streamlit.

Example `.env`:
```env
LLM_BASE_URL=http://YOUR_GPU_HOST:8000/v1
LLM_API_KEY=
LLM_MODEL=Qwen/Qwen2.5-1.5B-Instruct
```
The model must already be served by your GPU endpoint. This app does not download or train a model.

## Test plan (first 30 minutes)
1. Run the app and load the default prospect.
2. Analyze the sample incoming email; check intent and pain terms.
3. Generate a draft in fallback mode; verify subject/body and evaluation render.
4. Edit the draft; re-evaluate and mark approved.
5. Configure the cloud model endpoint and repeat generation.
6. Test 10 varied sample emails: positive, objection, pricing, meeting request, ambiguous.

## Architecture
`Streamlit UI -> preprocessing/intelligence -> TF-IDF retrieval -> LLM generation -> heuristic evaluator -> human review`

## Important
This is a prototype, not a production system. Do not paste sensitive customer data without authorization. The score is a heuristic checklist, not a probability of reply or meeting booking. No email is sent automatically.
