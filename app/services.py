from app.transcript_processor import YouTubeTranscriptProcessor
from app.summarizer import TranscriptSummarizer
from app.vector_store import VectorStoreManager
from app.qa_engine import QAEngine
import threading


class VideoSessionStore:

    def __init__(self):
        self._sessions = {}
        self._lock = threading.RLock()

    def get_state(self, session_id):

        with self._lock:
            if session_id not in self._sessions:
                self._sessions[session_id] = {
                    "transcript": "",
                    "summary": "",
                    "retriever": None
                }

            return self._sessions[session_id]

    def update_state(self, session_id, data):

        with self._lock:
            self._sessions[session_id] = {
                "transcript": data["transcript"],
                "summary": data["summary"],
                "retriever": data["retriever"]
            }

    def clear_state(self, session_id):

        with self._lock:
            self._sessions.pop(session_id, None)

class YouTubeSummarizerService:

    def __init__(self):
        self.processor = YouTubeTranscriptProcessor()
        self.summarizer = TranscriptSummarizer()
        self.vector_manager = VectorStoreManager()
        self.qa_engine = QAEngine()

    def process_video(self, video_url):

        result = self.processor.process_video(
            video_url,
            target_lang="en"
        )

        transcript = result["translated_text"]

        summary = self.summarizer.summarize(
            transcript
        )

        self.vector_manager.create_vector_store(
            transcript
        )

        retriever = self.vector_manager.get_retriever()

        return {
            "transcript": transcript,
            "summary": summary,
            "retriever": retriever
        }

    def ask_question(self, retriever, question):

        return self.qa_engine.ask(
            retriever,
            question
        )