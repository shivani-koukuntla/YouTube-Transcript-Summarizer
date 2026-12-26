# YouTube AI Assistant – Transcript Summarization & RAG

An AI-powered web application that extracts YouTube video transcripts, translates non-English transcripts into English, generates AI-powered summaries, and answers questions using Retrieval-Augmented Generation (RAG).

## Features

- Extract transcripts from YouTube videos.
- Detect the original transcript language.
- Translate non-English transcripts into English using NLLB-200.
- Generate concise summaries using BART.
- Split transcripts into chunks and generate semantic embeddings.
- Store and retrieve relevant transcript chunks using FAISS.
- Answer user questions using FLAN-T5 with retrieved transcript context.
- Download transcripts and summaries.
- Copy generated content through the web interface.

## Technology Stack

**Backend**
- Python
- Flask

**AI / NLP**
- Hugging Face Transformers
- PyTorch
- NLLB-200 – Translation
- BART – Summarization
- FLAN-T5 – Question Answering
- Sentence Transformers – Text Embeddings
- LangChain
- FAISS – Vector Search
- YouTube Transcript API
- Langdetect – Language Detection

**Frontend**
- HTML
- CSS
- JavaScript

## Application Workflow

1. User submits a YouTube video URL.
2. The application extracts the available transcript.
3. The transcript language is identified.
4. Non-English transcripts are translated into English using NLLB-200.
5. BART generates a summary of the transcript.
6. The transcript is split into smaller text chunks.
7. Sentence Transformers generates embeddings for the chunks.
8. FAISS stores the embeddings and retrieves relevant context.
9. FLAN-T5 generates answers using the retrieved transcript context.
10. Users can view, copy and download the transcript and summary.

## Project Structure

```text
YouTube-Transcript-Summarizer/
│
├── app/
│   ├── __init__.py
│   ├── config.py
│   ├── routes.py
│   ├── services.py
│   ├── transcript_processor.py
│   ├── summarizer.py
│   ├── vector_store.py
│   ├── qa_engine.py
│   │
│   ├── static/
│   │   ├── script.js
│   │   └── style.css
│   │
│   └── templates/
│       └── index.html
│
├── tests/
├── download_nllb.py
├── run.py
├── requirements.txt
├── .gitignore
└── README.md
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/shivani-koukuntla/YouTube-Transcript-Summarizer.git
cd YouTube-Transcript-Summarizer
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

### 3. Activate the environment

Windows:

```bash
venv\Scripts\activate
```

Linux / macOS:

```bash
source venv/bin/activate
```

### 4. Install dependencies

```bash
pip install -r requirements.txt
```

### 5. Download the NLLB translation model

```bash
python download_nllb.py
```

The application also uses Hugging Face models for summarization, question answering and embeddings. These models may be downloaded automatically when first initialized.

An internet connection is required for initial model downloads and YouTube transcript retrieval.

### 6. Run the application

```bash
python run.py
```

Open the application at:

```text
http://127.0.0.1:5000
```

## Configuration

Application settings and model identifiers are maintained in:

```text
app/config.py
```

For deployment, configure a secure Flask `SECRET_KEY` using an environment variable rather than relying on the development fallback.

## Future Improvements

- Timestamp-aware question answering.
- Support for YouTube playlists.
- Persistent chat history.
- Export summaries in additional formats.
- Deployment using Docker.
- Support for additional LLM providers.

## Author

Shivani Koukuntla