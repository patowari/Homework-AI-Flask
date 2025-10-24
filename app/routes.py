"""
Flask routes for the AI Grader Backend.
Equivalent to server.ts endpoints
"""
from datetime import datetime
from flask import Blueprint, request, jsonify
from werkzeug.utils import secure_filename
import os

from app.services.gemini_service import parse_teacher_key, grade_student_submission
from app.types import TeacherSolution

# Create blueprints
main_bp = Blueprint("main", __name__)
api_bp = Blueprint("api", __name__)

# Check if API key is configured
API_KEY = os.getenv("API_KEY")
GEMINI_SERVICE_AVAILABLE = API_KEY is not None


@main_bp.route("/", methods=["GET"])
def health_check():
    """Health check endpoint."""
    return jsonify({
        "message": "AI Grader Backend API is running!",
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "version": "1.0.0"
    })


@main_bp.route("/status", methods=["GET"])
def service_status():
    """Service status endpoint for debugging."""
    import platform
    import sys

    return jsonify({
        "server": "running",
        "services": {
            "geminiService": "loaded" if GEMINI_SERVICE_AVAILABLE else "failed"
        },
        "environment": {
            "pythonVersion": f"{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}",
            "platform": platform.system(),
            "geminiApiKey": "configured" if API_KEY else "missing"
        },
        "timestamp": datetime.utcnow().isoformat()
    })


@main_bp.route("/test-gemini", methods=["GET"])
def test_gemini():
    """Test Gemini API connectivity."""
    if not API_KEY:
        return jsonify({
            "error": "API_KEY not configured",
            "message": "Please set the API_KEY environment variable"
        }), 400

    try:
        import google.generativeai as genai

        genai.configure(api_key=API_KEY)
        models_to_test = [
            "models/gemini-2.5-flash",
            "models/gemini-2.5-pro",
        ]
        results = []

        for model_name in models_to_test:
            try:
                print(f"Testing Gemini model: {model_name}")
                model = genai.GenerativeModel(model_name)
                response = model.generate_content(f"Is the model {model_name} working? Respond with only 'yes'.")
                text = response.text
                success = text.strip().lower() == "yes"
                results.append({
                    "model": model_name,
                    "status": "available" if success else "failed",
                    "response": text[:200],
                    "success": success
                })
                print(f"✅ {model_name}: Available" if success else f"❌ {model_name}: Unexpected response")
            except Exception as e:
                results.append({
                    "model": model_name,
                    "status": "failed",
                    "error": str(e),
                    "success": False
                })
                print(f"❌ {model_name}: {str(e)}")

        available_models = [r for r in results if r["success"]]
        return jsonify({
            "geminiApiKey": "configured",
            "totalModelsTested": len(models_to_test),
            "availableModels": len(available_models),
            "results": results,
            "recommendation": (
                f"✅ Gemini API is working! {len(available_models)} models available."
                if available_models
                else "❌ No Gemini models are accessible. Check your API key and billing status."
            )
        })
    except Exception as e:
        print(f"Gemini API test failed: {str(e)}")
        return jsonify({
            "error": "Failed to test Gemini API",
            "details": str(e),
            "geminiApiKey": "configured but not working"
        }), 500


# Middleware to check API key before processing API requests
@api_bp.before_request
def check_api_key():
    """Check if API key is configured before processing API requests."""
    if not API_KEY:
        return jsonify({
            "error": "Service unavailable",
            "details": "Server is not configured with an API_KEY."
        }), 503

    if not GEMINI_SERVICE_AVAILABLE:
        return jsonify({
            "error": "Service unavailable",
            "details": "The Gemini Service failed to load. Check server logs."
        }), 503


@api_bp.route("/parse-key", methods=["POST"])
def parse_key():
    """Parse teacher's answer key PDF."""
    if "pdf" not in request.files:
        return jsonify({
            "error": "No PDF file uploaded. Please include a file in the 'pdf' field."
        }), 400

    file = request.files["pdf"]
    if file.filename == "":
        return jsonify({
            "error": "No file selected. Please choose a PDF file."
        }), 400

    try:
        print(f"Received file for parsing: {file.filename}")
        pdf_buffer = file.read()
        mime_type = file.content_type or "application/pdf"

        solution = parse_teacher_key(pdf_buffer, mime_type)
        return jsonify(solution.to_dict()), 200
    except Exception as e:
        print(f"Error in /api/parse-key: {str(e)}")
        return jsonify({
            "error": "Failed to process the answer key.",
            "details": str(e)
        }), 500


@api_bp.route("/grade-submission", methods=["POST"])
def grade_submission():
    """Grade student's submission."""
    if "studentPdf" not in request.files:
        return jsonify({
            "error": "No student PDF file uploaded. Please include a file in the 'studentPdf' field."
        }), 400

    if "teacherKey" not in request.form:
        return jsonify({
            "error": "No teacher key provided. Please include a stringified JSON in the 'teacherKey' field."
        }), 400

    file = request.files["studentPdf"]
    if file.filename == "":
        return jsonify({
            "error": "No file selected. Please choose a PDF file."
        }), 400

    try:
        print(f"Received file for grading: {file.filename}")
        pdf_buffer = file.read()
        mime_type = file.content_type or "application/pdf"

        # Parse teacher key JSON
        import json
        teacher_key_data = json.loads(request.form["teacherKey"])
        teacher_key = TeacherSolution.from_dict(teacher_key_data)

        report = grade_student_submission(pdf_buffer, mime_type, teacher_key)
        return jsonify(report.to_dict()), 200

    except json.JSONDecodeError as e:
        print(f"Error parsing teacher key JSON: {str(e)}")
        return jsonify({
            "error": "Invalid JSON format for teacherKey.",
            "details": str(e)
        }), 400
    except Exception as e:
        print(f"Error in /api/grade-submission: {str(e)}")
        return jsonify({
            "error": "Failed to grade the submission.",
            "details": str(e)
        }), 500
