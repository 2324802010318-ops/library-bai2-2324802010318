import os
from flask import Flask
from dotenv import load_dotenv
from . import db, auth, books

def create_app():
    load_dotenv()
    app = Flask(__name__, template_folder="../templates")
    app.secret_key = os.getenv("SECRET_KEY", "dev-key")

    @app.context_processor
    def inject_mssv():
        return {"mssv": os.getenv("MSSV", "2324802010318")}

    @app.cli.command("init-db")
    def init_db_cmd():
        db.init_db()
        print("Init DB OK")

    app.register_blueprint(auth.bp)
    app.register_blueprint(books.bp)
    return app
