import io
import logging
import uuid

from flask import (
    Blueprint,
    current_app,
    render_template,
    request,
    send_file,
    session
)
main = Blueprint("main", __name__)


def get_service():
    return current_app.extensions["youtube_service"]


def get_session_id():

    if "video_session_id" not in session:
        session["video_session_id"] = str(uuid.uuid4())

    return session["video_session_id"]


def get_video_state():

    session_id = get_session_id()

    store = current_app.extensions["video_session_store"]

    return store.get_state(session_id)


@main.route("/", methods=["GET", "POST"])
def home():

    state = get_video_state()

    transcript = ""
    summary = ""
    error = ""

    if request.method == "POST":

        video_url = request.form.get("video_url", "").strip()

        try:
            result = get_service().process_video(video_url)

            session_id = get_session_id()

            store = current_app.extensions["video_session_store"]

            store.update_state(
                    session_id,
                        result
                            )

            state = get_video_state()

            transcript = state["transcript"]
            summary = state["summary"]

        except Exception as e:
            logging.exception("Video processing failed")
            error = str(e)

    return render_template(
        "index.html",
        transcript=transcript,
        summary=summary,
        error=error
    )


@main.route("/ask", methods=["POST"])
def ask():

    state = get_video_state()

    error = ""
    answer = ""
    context = ""

    retriever = state.get("retriever")
    question = request.form.get("question", "").strip()

    if retriever is None:
        error = "Please process a YouTube video first."

    elif not question:
        error = "Please enter a question."

    else:
        try:
            result = get_service().ask_question(
                retriever,
                question
            )

            answer = result["answer"]
            context = result["context"]

        except Exception as e:
            logging.exception("Question answering failed")
            error = str(e)

    return render_template(
        "index.html",
        answer=answer,
        context=context,
        transcript=state.get("transcript", ""),
        summary=state.get("summary", ""),
        error=error
    )


@main.route("/download/transcript")
def download_transcript():

    transcript = get_video_state().get("transcript", "")

    if not transcript:
        return "No transcript available. Process a video first.", 404

    buffer = io.BytesIO(transcript.encode("utf-8"))
    buffer.seek(0)

    return send_file(
        buffer,
        as_attachment=True,
        download_name="transcript.txt",
        mimetype="text/plain"
    )


@main.route("/download/summary")
def download_summary():

    summary = get_video_state().get("summary", "")

    if not summary:
        return "No summary available. Process a video first.", 404

    buffer = io.BytesIO(summary.encode("utf-8"))
    buffer.seek(0)

    return send_file(
        buffer,
        as_attachment=True,
        download_name="summary.txt",
        mimetype="text/plain"
    )