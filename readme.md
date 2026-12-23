# 🎥 YouTube AI Assistant using Retrieval-Augmented Generation (RAG)

An AI-powered web application that extracts YouTube transcripts, generates intelligent summaries, and answers user questions using Retrieval-Augmented Generation (RAG).

---

## Features

- Extract YouTube transcripts
- Automatic language detection
- Translation to English
- AI-generated summaries
- Question Answering using RAG
- Semantic Search using FAISS
- Download transcript
- Download summary
- Copy transcript and summary
- Responsive web interface

---

## Tech Stack

### Backend

- Python
- Flask

### AI / NLP

- Hugging Face Transformers
- LangChain
- Sentence Transformers
- FAISS
- FLAN-T5
- BART
- YouTube Transcript API

### Frontend

- HTML
- CSS
- JavaScript

---

## Project Architecture

YouTube Video

↓

Transcript Extraction

↓

Translation

↓

Text Chunking

↓

Embeddings

↓

FAISS Vector Store

↓

Question Answering (RAG)

↓

Summary Generation

↓

Web Interface

---

## Folder Structure

```text
YouTube-AI-Assistant/

│
├── app.py
├── config.py
├── transcript_processor.py
├── summarizer.py
├── vector_store.py
├── qa_engine.py
├── requirements.txt
├── README.md
├── .gitignore
│
├── templates/
│   └── index.html
│
├── static/
│   ├── style.css
│   └── script.js
```

---

## Installation

Clone the repository

```bash
git clone https://github.com/yourusername/youtube-ai-assistant-rag.git
```

Create virtual environment

```bash
python -m venv venv
```

Activate

Windows

```bash
venv\Scripts\activate
```

Linux / macOS

```bash
source venv/bin/activate
```

Install dependencies

```bash
pip install -r requirements.txt
```

Run

```bash
python app.py
```

Open

```
http://127.0.0.1:5000
```

---

## Screenshots

Add screenshots here

- Home Page
- Transcript
- Summary
- Question Answering

---

## Future Improvements

- Support playlist summarization
- Timestamp-aware answers
- PDF export
- Chat history
- OpenAI / Azure OpenAI support
- Docker deployment

---

## Author

Shivani
