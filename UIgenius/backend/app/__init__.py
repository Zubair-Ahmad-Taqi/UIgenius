from flask import Flask
from app.routes.chat import chat_bp
import os

def create_app():
    app = Flask(
        __name__,
        template_folder=os.path.join(os.path.dirname(__file__), "templates"),
        static_folder=os.path.join(os.path.dirname(__file__), "static")
    )
    
    # Load configuration
    from app.config import DevelopmentConfig
    app.config.from_object(DevelopmentConfig)

    app.register_blueprint(chat_bp)
    return app
