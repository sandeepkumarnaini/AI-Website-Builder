# Form & Field — Website Change Agent

A small end-to-end demo for editing a React landing page through a Python terminal chatbot. The website is a fictional Brooklyn interior design studio.

## Run the website

```powershell
npm.cmd install
npm.cmd run dev
```

Open the local URL printed by Vite (normally `http://localhost:5173`). The site uses React and Vite's Node.js development server. Its section content lives in `src/content/site.json` and is rendered by React.

## Run the terminal chatbot

Requires Python 3.12 or newer. Python 3.13 is installed in this environment; use the Windows Python launcher to select it explicitly:

```powershell
py -3.13 agent/website_agent.py
```

Try this request:

> Add a testimonials section with three short notes from clients.

The agent previews a content diff, asks before applying it, writes only `src/content/site.json`, and keeps a backup in `.agent-backups/`. Vite hot reloads the page so the new section appears in the browser. Use `/sections` to inspect the current sections, `/undo` to restore the last backup, or `/quit` to exit.

## AI provider

The chatbot requires Ollama and the `qwen2.5-coder:7b` model. It sends the request and current section list to Ollama's local chat API, validates the returned JSON, and only permits adding a supported section or updating its text and items. It never lets the model write React code or choose a file path. If Ollama or the model is unavailable, the chatbot reports the problem and does not modify the site.

On Windows, open the Ollama app and pull the model:

```powershell
ollama pull qwen2.5-coder:7b
```

Confirm it appears in `ollama list`, then run the chatbot. It connects to `http://127.0.0.1:11434` by default. `OLLAMA_MODEL`, `OLLAMA_BASE_URL`, and `OLLAMA_TIMEOUT_SECONDS` can override the model, local API endpoint, and request timeout. The default timeout is five minutes to allow for a cold model load. No Python packages are required; the agent uses Python's standard library.

## Quick non-interactive demo

```powershell
py -3.13 agent/website_agent.py --once "Add a testimonials section with three short notes from clients." --yes
```

The `--yes` switch skips the preview confirmation and is intended for scripted demos. Leave it off for interactive use. Run `py -3.13 agent/website_agent.py --undo` to restore the last saved content backup.

## Verification

```powershell
npm.cmd run build
py -3.13 agent/website_agent.py --once "Add a testimonials section with three short notes from clients." --yes
py -3.13 agent/website_agent.py --undo
```

The build checks the React app. With Ollama and the model running, the agent demo checks that a natural-language request changes the live content file, and undo checks the backup path. The intended file boundary is the single JSON content file; the diff is shown before an interactive change is accepted.
