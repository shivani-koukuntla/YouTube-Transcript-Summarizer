"""
app.py

Main Flask Application

Author:
Shivani
"""

from flask import (

    Flask,

    render_template,

    request,

    send_file

)

import io

from transcript_processor import (

    YouTubeTranscriptProcessor

)

from summarizer import (

    TranscriptSummarizer

)

from vector_store import (

    VectorStoreManager

)

from qa_engine import (

    QAEngine

)

from config import *

app = Flask(__name__)

###############################################################
# Load Models Once
###############################################################

processor = YouTubeTranscriptProcessor()

summarizer = TranscriptSummarizer()

vector_manager = VectorStoreManager()

qa_engine = QAEngine()

retriever = None

current_transcript = ""

current_summary = ""

###############################################################
# Home
###############################################################

@app.route("/", methods=["GET", "POST"])

def home():

    global retriever

    global current_summary

    global current_transcript

    summary = ""

    transcript = ""

    error = ""

    if request.method == "POST":

        video_url = request.form.get(

            "video_url"

        )

        try:

            ###################################################

            result = processor.process_video(

                video_url,

                target_lang="en"

            )

            transcript = result["translated_text"]

            current_transcript = transcript

            ###################################################

            summary = summarizer.summarize(

                transcript

            )

            current_summary = summary

            ###################################################

            vector_manager.create_vector_store(

                transcript

            )

            retriever = vector_manager.get_retriever()

        except Exception as e:

            error = str(e)

    return render_template(

        "index.html",

        transcript=transcript,

        summary=summary,

        error=error

    )

###############################################################
# Ask Question
###############################################################

@app.route("/ask", methods=["POST"])

def ask():

    global retriever

    answer = ""

    context = ""

    error = ""

    if retriever is None:

        error = "Please process a YouTube video first."

        return render_template(

            "index.html",

            error=error

        )

    question = request.form.get(

        "question"

    )

    try:

        result = qa_engine.ask(

            retriever,

            question

        )

        answer = result["answer"]

        context = result["context"]

    except Exception as e:

        error = str(e)

    return render_template(

        "index.html",

        answer=answer,

        context=context,

        transcript=current_transcript,

        summary=current_summary,

        error=error

    )

###############################################################
# Download Transcript
###############################################################

@app.route("/download/transcript")

def download_transcript():

    buffer = io.BytesIO()

    buffer.write(

        current_transcript.encode("utf-8")

    )

    buffer.seek(0)

    return send_file(

        buffer,

        as_attachment=True,

        download_name="transcript.txt",

        mimetype="text/plain"

    )

###############################################################
# Download Summary
###############################################################

@app.route("/download/summary")

def download_summary():

    buffer = io.BytesIO()

    buffer.write(

        current_summary.encode("utf-8")

    )

    buffer.seek(0)

    return send_file(

        buffer,

        as_attachment=True,

        download_name="summary.txt",

        mimetype="text/plain"

    )

###############################################################

if __name__ == "__main__":

    app.run(

        host=HOST,

        port=PORT,

        debug=DEBUG

    )