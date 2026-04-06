from flask import Flask, render_template
from auth.routes import auth_bp
from routes.api import api_bp

app = Flask(__name__)
from config import SECRET_KEY

app.secret_key = SECRET_KEY

# register blueprints
app.register_blueprint(auth_bp)
app.register_blueprint(api_bp)

@app.route("/")
def home():
    return render_template("index.html")
    
import os
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
