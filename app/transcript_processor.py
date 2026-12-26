
"""
transcript_processor.py

Handles:
1. YouTube video ID extraction
2. Original transcript retrieval
3. Language detection
4. Local translation using Hugging Face NLLB-200
5. Long transcript translation using token chunks
6. YouTube IP-block error handling

Author: Shivani
"""

import logging
import re
import threading

import torch

from langdetect import detect, LangDetectException
from transformers import AutoTokenizer, AutoModelForSeq2SeqLM
from huggingface_hub import snapshot_download

from youtube_transcript_api import (
    YouTubeTranscriptApi,
    NoTranscriptFound,
    TranscriptsDisabled,
    VideoUnavailable,
    IpBlocked
)


logger = logging.getLogger(__name__)


class YouTubeTranscriptProcessor:

    TRANSLATION_MODEL = "facebook/nllb-200-distilled-600M"

    LANGUAGE_CODES = {
        "af": "afr_Latn",
        "ar": "arb_Arab",
        "bn": "ben_Beng",
        "bg": "bul_Cyrl",
        "ca": "cat_Latn",
        "zh": "zho_Hans",
        "hr": "hrv_Latn",
        "cs": "ces_Latn",
        "da": "dan_Latn",
        "nl": "nld_Latn",
        "en": "eng_Latn",
        "fi": "fin_Latn",
        "fr": "fra_Latn",
        "de": "deu_Latn",
        "el": "ell_Grek",
        "he": "heb_Hebr",
        "hi": "hin_Deva",
        "hu": "hun_Latn",
        "id": "ind_Latn",
        "it": "ita_Latn",
        "ja": "jpn_Jpan",
        "ko": "kor_Hang",
        "ms": "zsm_Latn",
        "no": "nno_Latn",
        "fa": "pes_Arab",
        "pl": "pol_Latn",
        "pt": "por_Latn",
        "ro": "ron_Latn",
        "ru": "rus_Cyrl",
        "sr": "srp_Cyrl",
        "sk": "slk_Latn",
        "es": "spa_Latn",
        "sv": "swe_Latn",
        "th": "tha_Thai",
        "tr": "tur_Latn",
        "uk": "ukr_Cyrl",
        "vi": "vie_Latn",
        "ur": "urd_Arab"
    }

    # Shared models across processor instances.
    _shared_tokenizer = None
    _shared_model = None

    # Prevent concurrent model initialization.
    _model_lock = threading.Lock()

    # Protect shared tokenizer and model during translation.
    _inference_lock = threading.Lock()

    def __init__(self):

        self.api = YouTubeTranscriptApi()

        self.device = torch.device(
            "cuda" if torch.cuda.is_available() else "cpu"
        )

        self.tokenizer = self.__class__._shared_tokenizer
        self.translation_model = self.__class__._shared_model

        logger.info(
            "Transcript processor initialized on %s",
            self.device
        )

    ############################################################
    # Extract Video ID
    ############################################################

    def extract_video_id(self, url: str) -> str:

        if not url or not isinstance(url, str):
            raise ValueError("Please provide a valid YouTube URL.")

        url = url.strip()

        if re.fullmatch(r"[A-Za-z0-9_-]{11}", url):
            return url

        patterns = [
            r"(?:youtube\.com/watch\?.*?v=)([A-Za-z0-9_-]{11})",
            r"(?:youtu\.be/)([A-Za-z0-9_-]{11})",
            r"(?:youtube\.com/embed/)([A-Za-z0-9_-]{11})",
            r"(?:youtube\.com/shorts/)([A-Za-z0-9_-]{11})"
        ]

        for pattern in patterns:

            match = re.search(pattern, url)

            if match:
                return match.group(1)

        raise ValueError("Invalid YouTube URL.")

    ############################################################
    # Clean Text
    ############################################################

    def clean_text(self, text: str) -> str:

        if not text:
            return ""

        return " ".join(text.split())

    ############################################################
    # Detect Language
    ############################################################

    def detect_language(self, text: str) -> str:

        text = self.clean_text(text)

        if len(text) < 20:
            return "unknown"

        try:

            language = detect(text)

            if language in self.LANGUAGE_CODES:
                return language

            return "unknown"

        except LangDetectException:

            logger.warning("Language detection failed.")
            return "unknown"

    ############################################################
    # Load NLLB Model
    ############################################################

    def load_translation_model(self):

        if (
            self.tokenizer is not None
            and self.translation_model is not None
        ):
            return

        with self.__class__._model_lock:

            if self.__class__._shared_model is not None:

                self.tokenizer = self.__class__._shared_tokenizer
                self.translation_model = self.__class__._shared_model

                logger.info("Reusing loaded NLLB model.")
                return

            try:

                logger.info("Checking local NLLB model cache...")

                model_path = snapshot_download(
                    repo_id=self.TRANSLATION_MODEL,
                    local_files_only=True
                )

                logger.info("Loading NLLB tokenizer...")

                tokenizer = AutoTokenizer.from_pretrained(
                    model_path,
                    local_files_only=True
                )

                logger.info("Loading NLLB model...")

                model = AutoModelForSeq2SeqLM.from_pretrained(
                    model_path,
                    local_files_only=True
                )

                model.to(self.device)
                model.eval()

                self.__class__._shared_tokenizer = tokenizer
                self.__class__._shared_model = model

                self.tokenizer = tokenizer
                self.translation_model = model

                logger.info("NLLB model loaded successfully.")

            except Exception as e:

                logger.exception("NLLB model loading failed.")

                raise RuntimeError(
                    f"Could not load translation model: {e}"
                ) from e

    ############################################################
    # Split Text into Token Chunks
    ############################################################

    def split_into_chunks(self, text: str, max_tokens=400):

        self.load_translation_model()

        token_ids = self.tokenizer.encode(
            text,
            add_special_tokens=False
        )

        chunks = []

        for start in range(0, len(token_ids), max_tokens):

            chunk_ids = token_ids[start:start + max_tokens]

            chunk_text = self.tokenizer.decode(
                chunk_ids,
                skip_special_tokens=True
            )

            if chunk_text.strip():
                chunks.append(chunk_text)

        return chunks

    ############################################################
    # Translate One Chunk
    ############################################################

    def translate_chunk(
        self,
        text: str,
        source_language: str,
        target_language: str = "en"
    ):

        source_code = self.LANGUAGE_CODES.get(source_language)
        target_code = self.LANGUAGE_CODES.get(target_language)

        if not source_code:
            raise ValueError(
                f"Unsupported source language: {source_language}"
            )

        if not target_code:
            raise ValueError(
                f"Unsupported target language: {target_language}"
            )

        self.load_translation_model()

        self.tokenizer.src_lang = source_code

        inputs = self.tokenizer(
            text,
            return_tensors="pt",
            truncation=True,
            max_length=512
        )

        inputs = {
            key: value.to(self.device)
            for key, value in inputs.items()
        }

        target_token_id = self.tokenizer.convert_tokens_to_ids(
            target_code
        )

        if target_token_id == self.tokenizer.unk_token_id:
            raise ValueError(
                f"Invalid NLLB target language: {target_code}"
            )

        with torch.inference_mode():

            output = self.translation_model.generate(
                **inputs,
                forced_bos_token_id=target_token_id,
                max_new_tokens=256,
                num_beams=4,
                repetition_penalty=1.2,
                no_repeat_ngram_size=3,
                length_penalty=1.0,
                early_stopping=True
            )

        return self.tokenizer.batch_decode(
            output,
            skip_special_tokens=True
        )[0].strip()

    ############################################################
    # Translate Complete Transcript
    ############################################################

    def translate_text(
        self,
        text: str,
        source="auto",
        target="en"
    ):

        text = self.clean_text(text)

        if not text:
            raise ValueError("Transcript is empty.")

        if source == "auto":
            source = self.detect_language(text)

        if source == "unknown":
            raise ValueError(
                "Unable to detect transcript language."
            )

        if source == target:
            return text

        if source not in self.LANGUAGE_CODES:
            raise ValueError(
                f"Unsupported source language: {source}"
            )

        if target not in self.LANGUAGE_CODES:
            raise ValueError(
                f"Unsupported target language: {target}"
            )

        self.load_translation_model()

        translated_chunks = []

        # Protect shared tokenizer language configuration,
        # tokenization and model inference together.
        with self.__class__._inference_lock:

            self.tokenizer.src_lang = self.LANGUAGE_CODES[source]

            chunks = self.split_into_chunks(text)

            logger.info(
                "Transcript divided into %d translation chunks.",
                len(chunks)
            )

            for index, chunk in enumerate(chunks, start=1):

                logger.info(
                    "Translating chunk %d/%d...",
                    index,
                    len(chunks)
                )

                translated = self.translate_chunk(
                    chunk,
                    source_language=source,
                    target_language=target
                )

                if not translated:
                    raise RuntimeError(
                        f"Empty translation for chunk {index}."
                    )

                translated_chunks.append(translated)

        result = " ".join(translated_chunks)

        logger.info("Translation completed successfully.")

        return result

    ############################################################
    # Fetch Original Transcript
    ############################################################

    def get_transcript(self, video_url: str):

        video_id = self.extract_video_id(video_url)

        logger.info("Video ID: %s", video_id)

        try:

            transcript_list = self.api.list(video_id)

            transcript = None

            # Prefer an original English transcript.
            try:

                transcript = transcript_list.find_transcript(["en"])

                logger.info("English transcript found.")

            except NoTranscriptFound:

                logger.info("English transcript unavailable.")

            # Otherwise use the first available original transcript.
            # Do NOT call transcript.translate("en").
            if transcript is None:

                transcript = next(iter(transcript_list), None)

            if transcript is None:
                raise RuntimeError("No transcript found.")

            logger.info(
                "Using original transcript: %s",
                transcript.language
            )

            # Fetch original captions only.
            transcript_data = transcript.fetch()

            full_text = []

            for item in transcript_data:

                if hasattr(item, "text"):
                    full_text.append(item.text)

                elif isinstance(item, dict):
                    full_text.append(item.get("text", ""))

            transcript_text = self.clean_text(
                " ".join(full_text)
            )

            if not transcript_text:
                raise RuntimeError("Retrieved transcript is empty.")

            original_language = (
                transcript.language_code.split("-")[0].lower()
            )

            detected_language = self.detect_language(transcript_text)

            if original_language not in self.LANGUAGE_CODES:
                original_language = detected_language

            return {
                "text": transcript_text,
                "language": original_language,
                "detected_language": detected_language,
                "original_language": transcript.language,
                "original_language_code": transcript.language_code,
                "is_generated": transcript.is_generated
            }

        except IpBlocked as e:

            logger.error(
                "YouTube blocked transcript requests from this network."
            )

            raise RuntimeError(
                "YouTube is temporarily blocking transcript requests "
                "from this network. Please try again later."
            ) from e

        except TranscriptsDisabled as e:

            raise RuntimeError(
                "Subtitles are disabled for this video."
            ) from e

        except VideoUnavailable as e:

            raise RuntimeError(
                "The video is unavailable."
            ) from e

        except NoTranscriptFound as e:

            raise RuntimeError(
                "No transcript was found for this video."
            ) from e

        except Exception as e:

            logger.exception("Transcript extraction failed.")

            raise RuntimeError(
                f"Transcript extraction failed: {e}"
            ) from e

    ############################################################
    # Complete Processing Pipeline
    ############################################################

    def process_video(
        self,
        video_url: str,
        target_lang: str = "en"
    ):

        result = self.get_transcript(video_url)

        original_text = result["text"]
        source_language = result["language"]

        logger.info(
            "Original transcript language: %s",
            source_language
        )

        if source_language == target_lang:

            logger.info(
                "Transcript already in target language. "
                "Skipping translation."
            )

            translated_text = original_text
            translation_performed = False

        else:

            logger.info(
                "Translating %s to %s",
                source_language,
                target_lang
            )

            translated_text = self.translate_text(
                original_text,
                source=source_language,
                target=target_lang
            )

            translation_performed = True

        result["translated_text"] = translated_text
        result["translation_language"] = target_lang
        result["translation_performed"] = translation_performed

        logger.info("Transcript processing completed.")

        return result
