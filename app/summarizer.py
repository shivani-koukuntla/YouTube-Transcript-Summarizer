
"""
summarizer.py

Handles transcript summarization using
Facebook BART Large CNN model.

Implements token-based Map-Reduce summarization.

Author:
Shivani
"""

import textwrap

from transformers import pipeline

from .config import (
    SUMMARY_MODEL,
    SUMMARY_MAX_LENGTH,
    SUMMARY_MIN_LENGTH
)


class TranscriptSummarizer:

    # Keep input comfortably below BART's 1024-token limit
    CHUNK_SIZE = 900

    def __init__(self):

        print("Loading Summary Model...")

        self.summarizer = pipeline(
            "summarization",
            model=SUMMARY_MODEL
        )

        self.tokenizer = self.summarizer.tokenizer

        print("Summary Model Loaded.")

    ############################################################
    # Clean Transcript
    ############################################################

    def clean_text(self, text):

        text = " ".join(text.split())

        return text

    ############################################################
    # Split Transcript into Token Chunks
    ############################################################

    def split_into_chunks(self, text):

        token_ids = self.tokenizer.encode(
            text,
            add_special_tokens=False
        )

        chunks = []

        for start in range(0, len(token_ids), self.CHUNK_SIZE):

            chunk_tokens = token_ids[
                start:start + self.CHUNK_SIZE
            ]

            chunk_text = self.tokenizer.decode(
                chunk_tokens,
                skip_special_tokens=True
            )

            if chunk_text.strip():
                chunks.append(chunk_text)

        return chunks

    ############################################################
    # Summarize Individual Chunk
    ############################################################

    def summarize_chunk(self, chunk):

        token_count = len(
            self.tokenizer.encode(
                chunk,
                add_special_tokens=True
            )
        )

        # Avoid requesting an output longer than a short input
        max_length = min(
            SUMMARY_MAX_LENGTH,
            max(20, token_count // 2)
        )

        min_length = min(
            SUMMARY_MIN_LENGTH,
            max(5, max_length // 3)
        )

        if min_length >= max_length:
            min_length = max(5, max_length - 5)

        summary = self.summarizer(
            chunk,
            max_length=max_length,
            min_length=min_length,
            do_sample=False
        )[0]["summary_text"]

        return summary

    ############################################################
    # Generate Summary using Map-Reduce
    ############################################################

    def generate_summary(self, transcript):

        transcript = self.clean_text(transcript)

        if not transcript:
            raise ValueError("Transcript is empty.")

        # Map: Split transcript into manageable chunks
        chunks = self.split_into_chunks(transcript)

        print(f"Transcript divided into {len(chunks)} chunks.")

        # Map: Summarize every chunk independently
        chunk_summaries = []

        for index, chunk in enumerate(chunks):

            print(
                f"Summarizing chunk {index + 1}/{len(chunks)}..."
            )

            summary = self.summarize_chunk(chunk)

            chunk_summaries.append(summary)

        # Reduce: Combine chunk summaries
        combined_summary = " ".join(chunk_summaries)

        # Repeat reduction if the combined text is still too long
        while len(
            self.tokenizer.encode(
                combined_summary,
                add_special_tokens=False
            )
        ) > self.CHUNK_SIZE:

            print("Reducing intermediate summaries...")

            summary_chunks = self.split_into_chunks(
                combined_summary
            )

            reduced_summaries = []

            for chunk in summary_chunks:

                reduced_summaries.append(
                    self.summarize_chunk(chunk)
                )

            new_summary = " ".join(reduced_summaries)

            # Safety check to prevent an endless reduction loop
            if new_summary.strip() == combined_summary.strip():
                break

            combined_summary = new_summary

        # Final reduction
        if len(
            self.tokenizer.encode(
                combined_summary,
                add_special_tokens=False
            )
        ) <= self.CHUNK_SIZE:

            combined_summary = self.summarize_chunk(
                combined_summary
            )

        return combined_summary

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
