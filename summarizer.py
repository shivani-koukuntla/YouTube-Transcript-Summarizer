"""
summarizer.py

Handles transcript summarization using
Facebook BART Large CNN model.

Author:
Shivani
"""

import textwrap

from transformers import pipeline

from config import (
    SUMMARY_MODEL,
    SUMMARY_MAX_LENGTH,
    SUMMARY_MIN_LENGTH
)


class TranscriptSummarizer:

    def __init__(self):

        print("Loading Summary Model...")

        self.summarizer = pipeline(

            "summarization",

            model=SUMMARY_MODEL

        )

        print("Summary Model Loaded.")

    ############################################################
    # Clean Transcript
    ############################################################

    def clean_text(self, text):

        text = " ".join(text.split())

        return text

    ############################################################
    # Generate Raw Summary
    ############################################################

    def generate_summary(self, transcript):

        transcript = self.clean_text(transcript)

        summary = self.summarizer(

            transcript,

            max_length=SUMMARY_MAX_LENGTH,

            min_length=SUMMARY_MIN_LENGTH,

            do_sample=False

        )[0]["summary_text"]

        return summary

    ############################################################
    # Beautify Summary
    ############################################################

    def format_summary(self, summary):

        wrapped = textwrap.fill(summary, width=100)

        formatted = f"""

📌 OVERVIEW

{wrapped}

--------------------------------------------------------

💡 KEY TAKEAWAYS

• This summary is automatically generated
  using Facebook BART Large CNN.

• The important information from the
  transcript has been condensed.

• Ask questions in the AI Assistant
  for more detailed information.

--------------------------------------------------------

"""

        return formatted

    ############################################################
    # Complete Pipeline
    ############################################################

    def summarize(self, transcript):

        raw = self.generate_summary(transcript)

        return self.format_summary(raw)