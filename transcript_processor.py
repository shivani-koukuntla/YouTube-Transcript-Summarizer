"""
transcript_processor.py

This module handles:

1. Extract YouTube Video ID
2. Fetch Transcript
3. Detect Language
4. Translate Transcript
5. Return Clean Transcript

Author:
Shivani
"""

import logging
import re

from deep_translator import GoogleTranslator
from langdetect import detect

from youtube_transcript_api import (
    YouTubeTranscriptApi,
    NoTranscriptFound,
    TranscriptsDisabled,
    VideoUnavailable
)

logging.basicConfig(level=logging.INFO)

logger = logging.getLogger(__name__)


class YouTubeTranscriptProcessor:

    def __init__(self):

        self.api = YouTubeTranscriptApi()

        self.supported_languages = {

            "af":"Afrikaans",
            "ar":"Arabic",
            "bn":"Bengali",
            "bg":"Bulgarian",
            "ca":"Catalan",
            "zh":"Chinese",
            "hr":"Croatian",
            "cs":"Czech",
            "da":"Danish",
            "nl":"Dutch",
            "en":"English",
            "fi":"Finnish",
            "fr":"French",
            "de":"German",
            "el":"Greek",
            "he":"Hebrew",
            "hi":"Hindi",
            "hu":"Hungarian",
            "id":"Indonesian",
            "it":"Italian",
            "ja":"Japanese",
            "ko":"Korean",
            "ms":"Malay",
            "no":"Norwegian",
            "fa":"Persian",
            "pl":"Polish",
            "pt":"Portuguese",
            "ro":"Romanian",
            "ru":"Russian",
            "sr":"Serbian",
            "sk":"Slovak",
            "es":"Spanish",
            "sv":"Swedish",
            "th":"Thai",
            "tr":"Turkish",
            "uk":"Ukrainian",
            "vi":"Vietnamese",
            "ur":"Urdu"

        }

    #############################################################
    # Extract Video ID
    #############################################################

    def extract_video_id(self, url: str) -> str:
        """
        Extracts the YouTube Video ID
        from multiple URL formats.
        """

        patterns = [

            r"(?:v=|\/)([0-9A-Za-z_-]{11}).*",

            r"youtu\.be\/([0-9A-Za-z_-]{11})",

            r"embed\/([0-9A-Za-z_-]{11})"

        ]

        for pattern in patterns:

            match = re.search(pattern, url)

            if match:

                return match.group(1)

        return url.strip()

    #############################################################
    # Detect Language
    #############################################################

    def detect_language(self, text: str):

        try:

            language = detect(text)

            if language in self.supported_languages:

                return language

            return "unknown"

        except Exception:

            return "unknown"

    #############################################################
    # Translate Transcript
    #############################################################

    def translate_text(

        self,

        text,

        source="auto",

        target="en"

    ):

        try:

            if source == "auto":

                source = self.detect_language(text)

            if source == target:

                return text

            logger.info(

                f"Translating from {source} to {target}"

            )

            translated = GoogleTranslator(

                source=source,

                target=target

            ).translate(text)

            return translated

        except Exception as e:

            logger.warning(e)

            return text

    #############################################################
    # Fetch Transcript
    #############################################################

    def get_transcript(self, video_url):

        video_id = self.extract_video_id(video_url)

        logger.info(f"Video ID : {video_id}")

        try:

            transcript_list = self.api.list(video_id)

            transcript = None

            #################################################
            # Prefer English Transcript
            #################################################

            try:

                transcript = transcript_list.find_transcript(

                    ["en"]

                )

                logger.info("English transcript found.")

            except NoTranscriptFound:

                logger.info(

                    "English transcript unavailable."

                )

            #################################################
            # Otherwise use first transcript
            #################################################

            if transcript is None:

                transcript = next(iter(transcript_list))

                logger.info(

                    f"Using {transcript.language}"

                )

            #################################################
            # Fetch Transcript
            #################################################

            transcript_data = transcript.fetch()

            full_text = []

            for item in transcript_data:

                if hasattr(item, "text"):

                    full_text.append(item.text)

                elif isinstance(item, dict):

                    full_text.append(item["text"])

            transcript_text = " ".join(full_text)

            detected_language = self.detect_language(

                transcript_text

            )

            return {

                "text": transcript_text,

                "language": detected_language,

                "original_language": transcript.language_code,

                "is_generated": transcript.is_generated

            }

        #################################################
        # Exception Handling
        #################################################

        except TranscriptsDisabled:

            raise RuntimeError(

                "Subtitles are disabled for this video."

            )

        except VideoUnavailable:

            raise RuntimeError(

                "The video is unavailable."

            )

        except NoTranscriptFound:

            raise RuntimeError(

                "No transcript was found."

            )

        except Exception as e:

            logger.exception(e)

            raise RuntimeError(

                f"Transcript extraction failed.\n{e}"

            )

    #############################################################
    # Complete Processing
    #############################################################

    def process_video(

        self,

        video_url,

        target_lang="en"

    ):

        result = self.get_transcript(video_url)

        if result is None:

            return None

        if result["language"] != target_lang:

            logger.info(

                "Translation Started..."

            )

            translated = self.translate_text(

                result["text"],

                source=result["language"],

                target=target_lang

            )

            result["translated_text"] = translated

        else:

            result["translated_text"] = result["text"]

        logger.info(

            "Transcript Processing Completed."

        )

        return result