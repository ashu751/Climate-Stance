# Deployment

The app is a Docker web service (`Dockerfile`, FastAPI in `app/main.py`). The trained weights are not in GitHub; they sit in a private Hugging Face **model** repo and the app downloads them on startup (`MODEL_REPO`, `HF_TOKEN`).

## Option 0: free, from your Kaggle session (temporary link)
Hugging Face now requires a PRO plan to run Docker Spaces. The free alternative is to serve the app from the notebook session that holds the exported models, through a free Cloudflare quick tunnel. In a new cell after the export (repo cloned from GitHub):
```
!git clone https://github.com/ashu751/Climate-Stance.git /kaggle/working/repo
!python /kaggle/working/repo/scripts/serve_with_tunnel.py --model /kaggle/working/export --group-id <group_id>
```
The cell stays running and prints a `https://....trycloudflare.com` link. Open `/health` until it says ready. The link dies when the session stops and changes on every start, so run it just before your evaluation slot and keep the tab open. On a GPU session the models run on the GPU, so predictions are fast. Not an always-on deployment; use Render below if you need one.

## Hugging Face Spaces (needs a PRO plan since July 2026)
1. **Weights:** run the notebook with `EXPORT = True` and `HF_REPO` set (README section 1). Check that huggingface.co/<you>/indic-climate-stance shows three folders (`xlmr_pair`, `muril_pair`, `mdeberta_nli_ft`) and `ensemble.json`.
2. **Read token:** huggingface.co/settings/tokens, create a Fine-grained token with read access to that model repo. Name it `space-read`.
3. **Create the Space:** huggingface.co/new-space, SDK **Docker**, template Blank, hardware CPU basic (free), visibility Public (the evaluator needs the link).
4. **Settings of the Space, Variables and secrets:** secret `HF_TOKEN` = the read token; variables `MODEL_REPO` = `<you>/indic-climate-stance`, `GROUP_ID` = your group id.
5. **Push the code to the Space** (a Space is its own git repo, separate from GitHub). From the folder that contains `Dockerfile`:
   ```bash
   git clone https://huggingface.co/spaces/<you>/<space-name> space && cd space
   cp -r ../Climate-Stance/{src,app,predict.py,Dockerfile,requirements-serve.txt,.dockerignore} .
   cp ../Climate-Stance/docs/hf_space_README.md README.md
   git add -A && git commit -m "deploy" && git push      # password = a HF token with write access
   ```
6. The Space builds (5 to 10 minutes), then shows Running. The first start downloads the weights; `/health` says `loading`, then `ready`. Your link is `https://<you>-<space-name>.hf.space`.
7. Check: `curl <link>/health`, then try a comment and a small CSV on the page.

Free Spaces sleep after inactivity. Open the link a few minutes before the evaluation slot. Do a full 1,000 row upload test beforehand; if a long upload fails on the page, generate the file with `predict.py` instead.

## Render (alternative)
Needs a paid instance: Standard (2 GB) works with `STANCE_SEQUENTIAL=1` (one model in memory at a time, slow); Pro (4 GB) with `STANCE_SEQUENTIAL=0` and `STANCE_DTYPE=bf16` is fast. Create a Docker web service from the GitHub repo, health check path `/health`, set `MODEL_REPO`, `HF_TOKEN`, `GROUP_ID`. `render.yaml` has the settings. The free 512 MB instance cannot hold the models.

## Environment variables
`MODEL_REPO` (HF repo id or local folder), `HF_TOKEN` (if private), `GROUP_ID` (default name in `output_<id>.csv`), `STANCE_SEQUENTIAL` (0 or 1, default 0), `STANCE_DTYPE` (fp32 or bf16, default fp32), `MAX_ROWS` (default 5000).
