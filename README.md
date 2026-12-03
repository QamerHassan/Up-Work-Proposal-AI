# Upwork Proposal AI

<p align="center">
  <img src="assets/upwork-proposal-ai-banner.png" alt="Upwork Proposal AI - Premium AI Proposal Studio" width="100%">
</p>

<p align="center">
  <strong>A local-first proposal studio for thoughtful, evidence-based freelance proposals.</strong>
</p>

<p align="center">
  <img alt="Python" src="https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white">
  <img alt="Streamlit" src="https://img.shields.io/badge/UI-Streamlit-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white">
  <img alt="License" src="https://img.shields.io/badge/License-MIT-gold?style=for-the-badge">
</p>

---

## Overview

Turn a job post into a tailored proposal using your real experience, approved examples, and preferred voice.

Upwork Proposal AI combines a Streamlit interface with a modular AI backend, local SQLite profile and proposal storage, retrieval over approved examples, and polished document exports.

The goal is simple: help freelancers create personalized, professional, and evidence-based proposals instead of generic AI-generated responses.

## Highlights

- **Grounded Proposal Drafting:** Analyzes job descriptions and uses verified skills, projects, and achievements from your profile.
- **Multiple AI Generation Options:** Supports built-in offline mode, Ollama, OpenAI-compatible APIs, and Hugging Face models.
- **Approved Example Retrieval:** Retrieves relevant approved proposals while excluding rejected or unapproved entries.
- **DOCX and PDF Exports:** Generates professional, shareable proposal documents.
- **Dataset Studio:** Imports proposal examples and prepares training datasets.
- **Model Studio:** Supports LoRA fine-tuning workflows and model-output comparisons.
- **AI Guardrails:** Helps prevent invented credentials, unsupported metrics, generic openings, and false promises.
- **Local-First Storage:** Stores profile and proposal records in a local SQLite database.

## How It Works

1. Add your verified skills, project history, and achievements to your profile.
2. Paste an Upwork job description.
3. Choose your preferred tone and proposal length.
4. Generate a personalized proposal using your profile and relevant approved examples.
5. Review and refine the generated draft.
6. Export your final proposal as a DOCX or PDF document.

<p align="center">
  <img src="assets/project_workflow_diagram.png" alt="Upwork Proposal AI - Proposal Generation Workflow" width="850">
</p>

## Technology Stack

| Component | Technology |
|---|---|
| Programming Language | Python |
| Frontend Interface | Streamlit |
| Database | SQLite |
| AI Integration | OpenAI-compatible APIs |
| Local AI Models | Ollama |
| Model Ecosystem | Hugging Face |
| Fine-Tuning | LoRA |
| Document Export | DOCX and PDF |
| Testing | Pytest |

## Project Structure

```text
Up-Work-Proposal-AI/
│
├── app.py
├── config.py
├── README.md
├── requirements.txt
│
├── assets/
│   ├── upwork-proposal-ai-banner.png
│   └── project_workflow_diagram.png
│
├── database/
│   └── SQLite database files
│
├── modules/
│   ├── generation/
│   ├── retrieval/
│   ├── validation/
│   ├── export/
│   └── evaluation/
│
├── training/
│   ├── prepare_dataset.py
│   └── train_model.py
│
├── data/
│   └── Sample proposal dataset
│
├── tests/
│
└── output/
    └── diagrams/
```

## Getting Started

### Requirements

- Python 3.10 or newer
- Git
- Windows, macOS, or Linux

### 1. Clone the Repository

```bash
git clone https://github.com/QamerHassan/Up-Work-Proposal-AI.git
```

### 2. Navigate to the Project

```bash
cd Up-Work-Proposal-AI
```

### 3. Create a Virtual Environment

```bash
python -m venv .venv
```

### 4. Activate the Environment

**Windows PowerShell:**

```powershell
.venv\Scripts\Activate.ps1
```

**macOS / Linux:**

```bash
source .venv/bin/activate
```

### 5. Install Dependencies

```bash
pip install -r requirements.txt
```

### 6. Launch the Application

```bash
streamlit run app.py
```

Open the local URL provided by Streamlit, usually:

```text
http://localhost:8501
```

The built-in offline generator is available without an API key.

## AI Provider Configuration

For API-based generation, copy `.env.example` to `.env` and configure your provider credentials.

Example:

```env
AI_PROVIDER=openai_compatible
OPENAI_API_KEY=your_api_key
OPENAI_BASE_URL=https://api.openai.com/v1
OPENAI_MODEL=gpt-4o-mini
```

You can also configure Ollama and other OpenAI-compatible endpoints.

**Security:** Never upload your `.env` file or expose API keys in your GitHub repository.

## Fine-Tuning Workflow

The Model Studio can prepare ChatML datasets from approved proposal examples.

The command-line workflow includes:

```bash
python training/prepare_dataset.py
python training/train_model.py --epochs 3 --batch-size 2
```

Training requires optional machine-learning dependencies and suitable hardware.

Generated datasets and local model weights are machine-specific and should not be committed to Git.

## Testing

Run the automated test suite:

```bash
python -m pytest tests/ -v
```

## Privacy and Security

- Profile and proposal records are stored in a local SQLite database.
- API-based generation sends relevant prompts and context to the configured AI provider.
- API credentials should be stored in environment variables.
- Local databases, generated documents, caches, and training outputs should remain excluded from version control.
- Review your AI provider's privacy policies before sending sensitive information.

## Future Improvements

- Enhanced AI proposal personalization.
- Improved proposal quality evaluation.
- Additional AI model integrations.
- More export templates.
- Advanced freelancer profile management.
- Further optimization of retrieval and generation workflows.

## License

This project is licensed under the MIT License.

---

<p align="center">
  <strong>Upwork Proposal AI</strong>
  <br>
  Built with ❤️ by <strong>Qamer Hassan</strong>
</p>
