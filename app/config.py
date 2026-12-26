"""
config.py

Central configuration file for the application.
All AI models and application constants are defined here.
"""

# ==========================
# AI Models
# ==========================

# Summarization Model

import os

SECRET_KEY = os.environ.get(
    "SECRET_KEY",
    "local-development-secret-change-before-deployment"
)
SUMMARY_MODEL = "facebook/bart-large-cnn"

# Question Answering Model
QA_MODEL = "google/flan-t5-base"

# Embedding Model
EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"

# ==========================
# Text Chunking
# ==========================

CHUNK_SIZE = 800

CHUNK_OVERLAP = 100

# ==========================
# Summarization
# ==========================

SUMMARY_MAX_LENGTH = 180

SUMMARY_MIN_LENGTH = 70

# ==========================
# Question Answering
# ==========================

QA_MAX_LENGTH = 256

TOP_K_RESULTS = 3

# ==========================
# Flask
# ==========================

DEBUG = True
HOST = "127.0.0.1"
PORT = 5000