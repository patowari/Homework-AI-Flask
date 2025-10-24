"""
Entry point for the Flask application.
Run this file to start the server.
"""
import os
from app import create_app

# Load environment variables
from dotenv import load_dotenv
load_dotenv()

# Create Flask app
app = create_app()

if __name__ == "__main__":
    port = int(os.getenv("PORT", 3001))
    api_key = os.getenv("API_KEY")

    print(f"🚀 AI Grader backend listening at http://localhost:{port}")
    if not api_key:
        print("⚠️ WARNING: API_KEY environment variable is not set. The API will not work.")
    else:
        print("✓ API_KEY is configured.")

    app.run(host="0.0.0.0", port=port, debug=True)
