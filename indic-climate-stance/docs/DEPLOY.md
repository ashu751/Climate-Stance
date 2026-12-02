# Deployment

The app loads the models from a Hugging Face model repo (`MODEL_REPO`), so the weights never go into GitHub.

## Option A: Hugging Face Spaces (recommended, free, 16 GB RAM)
1. Make sure the three models are in your HF model repo (README section 1, step 3). Create a token at huggingface.co/settings/tokens (read access is enough for the Space).
2. huggingface.co/new-space: choose **Docker**, blank template, CPU basic (free). Name it e.g. `indic-climate-stance-demo`.
3. Space, Settings, Variables and secrets: add secrets `HF_TOKEN` (your token) and variables `MODEL_REPO` = `your-username/indic-climate-stance`, `GROUP_ID` = your group id.
4. Push the code to the Space. The Space needs a README with this header on top:
   ```
   ---
   title: Indic Climate Stance
   sdk: docker
   app_port: 7860
   ---
   ```
   Easiest way: clone the Space, copy `src/ app/ predict.py Dockerfile requirements-serve.txt` into it, add a `README.md` with the header above, `git push`.
5. The first build takes 5 to 10 minutes and the first start downloads the weights. When the status says Running, open the Space URL. That URL (`https://<user>-<space>.hf.space`) is the link for the evaluator. Test with `/health` and by uploading a small CSV.
Free Spaces go to sleep after inactivity. Open the URL a few minutes before your evaluation slot to wake it.

## Option B: Render
Render's free web service has 512 MB RAM, which is not enough for three base size transformers (about 3.2 GB in fp32). Choices:
* Paid instance with 4 GB or more (`render.yaml` is set to `pro`). New Web Service, connect the GitHub repo, runtime Docker, set `MODEL_REPO`, `HF_TOKEN`, `GROUP_ID`.
* Free instance: serve only the lightest model. Upload only one member folder plus an `ensemble.json` listing just that member, and expect about 1.2 GB, which still does not fit 512 MB. In practice Render free cannot host these models, so use Option A.

## Quick checks after deploying
```bash
curl $URL/health
curl -X POST $URL/predict -H 'Content-Type: application/json' -d '{"text":"ग्लोबल वार्मिंग एक झूठ है"}'
```
Run your own `input.csv` through the live app once and compare with `python predict.py` output: the two files should be identical.
