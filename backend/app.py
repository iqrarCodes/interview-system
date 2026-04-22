from flask import Flask
from flask_cors import CORS

app = Flask(__name__)

# Allow all origins for all routes (development only)
CORS(app, origins="*", methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"], 
     allow_headers=["Content-Type", "Authorization", "Accept"])

from dotenv import load_dotenv
load_dotenv()

from routes.auth_routes import auth
from routes.interview_routes import interview

app.register_blueprint(auth, url_prefix="/api")
app.register_blueprint(interview, url_prefix="/api")

if __name__ == "__main__":
      app.run(debug=True, use_reloader=False, port=5000)