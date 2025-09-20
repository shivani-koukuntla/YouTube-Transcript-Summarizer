from youtube_transcript_api import YouTubeTranscriptApi, NoTranscriptFound, TranscriptsDisabled
from deep_translator import GoogleTranslator
from langdetect import detect
import re

class YouTubeTranscriptProcessor:
    def __init__(self):
        self.supported_languages = {
            'af': 'Afrikaans', 'ar': 'Arabic', 'bn': 'Bengali',
            'bg': 'Bulgarian', 'ca': 'Catalan', 'zh': 'Chinese',
            'hr': 'Croatian', 'cs': 'Czech', 'da': 'Danish',
            'nl': 'Dutch', 'en': 'English', 'fi': 'Finnish',
            'fr': 'French', 'de': 'German', 'el': 'Greek',
            'he': 'Hebrew', 'hi': 'Hindi', 'hu': 'Hungarian',
            'id': 'Indonesian', 'it': 'Italian', 'ja': 'Japanese',
            'ko': 'Korean', 'ms': 'Malay', 'no': 'Norwegian',
            'fa': 'Persian', 'pl': 'Polish', 'pt': 'Portuguese',
            'ro': 'Romanian', 'ru': 'Russian', 'sr': 'Serbian',
            'sk': 'Slovak', 'es': 'Spanish', 'sv': 'Swedish',
            'th': 'Thai', 'tr': 'Turkish', 'uk': 'Ukrainian',
            'vi': 'Vietnamese', 'ur': 'Urdu'
        }

    def extract_video_id(self, url):
        patterns = [
            r'(?:v=|\/)([0-9A-Za-z_-]{11}).*',
            r'youtu\.be\/([0-9A-Za-z_-]{11})',
            r'embed\/([0-9A-Za-z_-]{11})'
        ]
        for pattern in patterns:
            match = re.search(pattern, url)
            if match:
                return match.group(1)
        return url

    def get_transcript(self, video_url, preferred_langs=None):
        if preferred_langs is None:
            preferred_langs = ['en']

        video_id = self.extract_video_id(video_url)

        try:
            transcript_list = YouTubeTranscriptApi.list_transcripts(video_id)
            transcript = None
            translated = False

            for lang in preferred_langs:
                try:
                    transcript = transcript_list.find_transcript([lang])
                    translated = False
                    break
                except:
                    continue

            if not transcript:
                try:
                    transcript = transcript_list.find_manually_created_transcript(
                        transcript_list._manually_created_transcripts.keys()
                    )
                    translated = True
                except:
                    try:
                        transcript = transcript_list.find_generated_transcript(
                            transcript_list._generated_transcripts.keys()
                        )
                        translated = True
                    except:
                        print("No suitable transcript found.")
                        return None

            transcript_data = transcript.fetch()
            full_text = " ".join([entry.text for entry in transcript_data])
            detected_lang = self.detect_language(full_text)

            return {
                'text': full_text,
                'language': detected_lang,
                'original_language': transcript.language_code,
                'was_translated': translated,
                'is_generated': transcript.is_generated
            }

        except Exception as e:
            print(f"Error getting transcript: {e}")
            return None

    def detect_language(self, text):
        try:
            lang = detect(text)
            return lang if lang in self.supported_languages else 'unknown'
        except:
            return 'unknown'

    def translate_text(self, text, target_lang='en', source_lang='auto'):
        try:
            if source_lang == 'auto':
                source_lang = self.detect_language(text)

            if source_lang == target_lang:
                return text

            translated = GoogleTranslator(source=source_lang, target=target_lang).translate(text)
            return translated
        except Exception as e:
            print(f"Translation error: {e}")
            return text

    def process_video(self, video_url, target_lang='en'):
        result = self.get_transcript(video_url)
        if not result:
            return None

        if result['language'] != target_lang:
            translated = self.translate_text(
                result['text'],
                target_lang=target_lang,
                source_lang=result['language']
            )
            result['translated_text'] = translated
            result['translated_to'] = target_lang

        return result
