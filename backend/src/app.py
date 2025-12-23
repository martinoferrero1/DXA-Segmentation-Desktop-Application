import os
from flask import Flask
from routes.image_routes import image_bp
from flask_cors import CORS
from dotenv import load_dotenv

load_dotenv()

def create_app():
    app = Flask(__name__)
    CORS(app)
    app.register_blueprint(image_bp, url_prefix="/api")
    return app

if __name__ == "__main__":
    app = create_app()

    debug = os.environ.get("DEBUG", "False").lower() == "true"
    port = int(os.environ.get("PORT", 5000))
    host = os.environ.get("HOST", "127.0.0.1")

    print(f"Running on http://{host}:{port} (debug={debug})")
    app.run(host=host, port=port, debug=debug)
