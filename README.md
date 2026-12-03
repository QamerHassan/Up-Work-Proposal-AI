# Upwork Proposal AI

<p align="center">
  <img src="assets/upwork-proposal-ai-banner.png" alt="Upwork Proposal AI - Premium AI Proposal Studio" width="100%" />
</p>

<p align="center"><strong>A local-first proposal studio for thoughtful, evidence-based freelance proposals.</strong></p>

<p align="center">
  <img alt="Python" src="https://img.shields.io/badge/Python-3.10%2B-3776AB?style=flat-square&logo=python&logoColor=white">
  <img alt="Streamlit" src="https://img.shields.io/badge/UI-Streamlit-FF4B4B?style=flat-square&logo=streamlit&logoColor=white">
  <img alt="License" src="https://img.shields.io/badge/License-MIT-gold?style=flat-square">
</p>

Turn a job post into a tailored proposal using your real experience, approved examples, and preferred voice. The app combines a Streamlit interface with a modular AI backend, local SQLite profile and proposal storage, retrieval over approved examples, and polished document exports.

## Highlights

- **Grounded proposal drafting** analyzes the job description and uses skills, projects, and achievements from your profile.
- **Multiple generation options** include a built-in offline mode, Ollama, OpenAI-compatible APIs, and Hugging Face models.
- **Approved-example retrieval** brings relevant, approved proposals into generation while excluding rejected or unapproved entries.
- **DOCX and PDF exports** create shareable proposal documents.
- **Dataset and model studio** imports examples, prepares training splits, supports LoRA fine-tuning workflows, and compares model output.
- **Guardrails** are designed to avoid invented credentials, unsupported metrics, generic openings, and false promises.

## Get started

### Requirements

- Python 3.10 or newer
- Windows, macOS, or Linux

### Install and run

```bash
git clone https://github.com/QamerHassan/Up-Work-Proposal-AI.git
cd Up-Work-Proposal-AI
python -m venv .venv
```

Activate the environment, then install and launch:

```bash
# Windows PowerShell
.venv\Scripts\Activate.ps1

# macOS / Linux: source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

Open the local URL printed by Streamlit (usually `http://localhost:8501`). The offline generator is the default and needs no API key.

## Configure an AI provider

For API-based generation, copy `.env.example` to `.env` and set the provider and credentials:

```env
AI_PROVIDER=openai_compatible
OPENAI_API_KEY=your_api_key
OPENAI_BASE_URL=https://api.openai.com/v1
OPENAI_MODEL=gpt-4o-mini
```

Ollama and other OpenAI-compatible endpoints can be configured in the app or environment. Keep `.env` private; it is excluded from Git.

## How it works

1. Add your verified skills, project history, and achievements to your profile.
2. Paste a job description and choose a tone and proposal length.
3. Review the generated draft, make it your own, and export it.
4. Optionally import prior examples and approve the ones suitable for retrieval or training.

<p align="center">
  <img src="output/diagrams/project_workflow_diagram.png" alt="Proposal generation workflow" width="850" />
</p>

## Fine-tuning workflow

The Model Studio can prepare ChatML datasets from approved examples. You can also use the command-line workflow:

```bash
python training/prepare_dataset.py
python training/train_model.py --epochs 3 --batch-size 2
```

Training requires the optional machine-learning packages and suitable hardware. See the in-app Model Studio for the Colab workflow and hardware guidance. Generated datasets and local model weights are machine-specific and are not committed.

## Project layout

```text
app.py                  Streamlit application
config.py               Configuration and paths
database/               SQLite schema and data access
modules/                Generation, retrieval, validation, export, and evaluation
training/               Dataset preparation and fine-tuning scripts
data/                   Sample proposal dataset
assets/                 README hero banner and project assets
output/diagrams/        Architecture and workflow illustrations
tests/                  Automated test suite
```

## Development

Install dependencies with `pip install -r requirements.txt`. Run the test suite with:

```bash
python -m pytest tests/ -v
```

## Privacy notes

Profile and proposal records are stored in a local SQLite database. API-based generation sends the relevant prompt and context to the provider you configure. Review provider policies before using sensitive information. Credentials, local databases, generated documents, caches, and training outputs are excluded from version control.

---

<p align="center">Made with ❤️ by Qamer Hassan</p>
