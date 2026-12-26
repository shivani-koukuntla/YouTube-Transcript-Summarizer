from flask import Flask


def create_app():

    app = Flask(__name__)

    app.config.from_object("app.config")

    # Initialise application services
    from app.services import (
        YouTubeSummarizerService,
        VideoSessionStore
    )

    app.extensions["youtube_service"] = (
        YouTubeSummarizerService()
    )

    app.extensions["video_session_store"] = (
        VideoSessionStore()
    )

    # Register routes
    from app.routes import main

    app.register_blueprint(main)

    return app