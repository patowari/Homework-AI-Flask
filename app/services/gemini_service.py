"""
Gemini AI Service for parsing teacher keys and grading student submissions.
Equivalent to geminiService.ts
"""
import base64
import json
import os
from typing import Dict, Any

import google.generativeai as genai
from app.types import TeacherSolution, GradingReport

# Initialize the Google GenAI client from environment variable
API_KEY = os.getenv("API_KEY")
if not API_KEY:
    raise ValueError("API_KEY environment variable is not set")

genai.configure(api_key=API_KEY)

# Define the JSON schema for the teacher's solution key
TEACHER_SOLUTION_SCHEMA = {
    "type": "object",
    "properties": {
        "overallScore": {
            "type": "integer",
            "description": "The total possible score, usually 100.",
        },
        "solutions": {
            "type": "array",
            "description": "An array of all questions and their solutions.",
            "items": {
                "type": "object",
                "properties": {
                    "questionNumber": {
                        "type": "integer",
                        "description": "The number of the question.",
                    },
                    "pageNumber": {
                        "type": "integer",
                        "description": "The page number where the question is found.",
                    },
                    "parts": {
                        "type": "array",
                        "description": "The sub-parts of the question (e.g., a, b, א, ב).",
                        "items": {
                            "type": "object",
                            "properties": {
                                "partLabel": {
                                    "type": "string",
                                    "description": "The label for the part, e.g., 'a' or 'א'.",
                                },
                                "solution": {
                                    "type": "object",
                                    "properties": {
                                        "hebrew": {
                                            "type": "string",
                                            "description": "Detailed step-by-step solution in Hebrew.",
                                        },
                                        "english": {
                                            "type": "string",
                                            "description": "Detailed step-by-step solution in English.",
                                        },
                                    },
                                    "required": ["hebrew", "english"],
                                },
                                "answer": {
                                    "type": "object",
                                    "properties": {
                                        "hebrew": {
                                            "type": "string",
                                            "description": "Final concise answer in Hebrew.",
                                        },
                                        "english": {
                                            "type": "string",
                                            "description": "Final concise answer in English.",
                                        },
                                    },
                                    "required": ["hebrew", "english"],
                                },
                            },
                            "required": ["partLabel", "solution", "answer"],
                        },
                    },
                },
                "required": ["questionNumber", "pageNumber", "parts"],
            },
        },
    },
    "required": ["overallScore", "solutions"],
}

# Define the JSON schema for the grading report
GRADING_REPORT_SCHEMA = {
    "type": "object",
    "properties": {
        "overallScore": {
            "type": "integer",
            "description": "The student's total score out of 100.",
        },
        "teacherFeedback": {
            "type": "string",
            "description": "Overall feedback from the teacher.",
        },
        "areaOfImprovement": {
            "type": "string",
            "description": "Specific areas where the student can improve.",
        },
        "results": {
            "type": "array",
            "description": "Detailed results for each question.",
            "items": {
                "type": "object",
                "properties": {
                    "questionNumber": {
                        "type": "integer",
                        "description": "The question number.",
                    },
                    "pageNumber": {
                        "type": "integer",
                        "description": "The page number of the question.",
                    },
                    "yourAnswer": {
                        "type": "string",
                        "description": "The student's answers formatted as text (e.g., 'a: answer text, b: answer text').",
                    },
                    "errors": {
                        "type": "string",
                        "description": "Description of errors found.",
                    },
                    "correctSolutions": {
                        "type": "string",
                        "description": "The correct solutions formatted as text (e.g., 'a: solution text, b: solution text').",
                    },
                },
                "required": ["questionNumber", "pageNumber", "yourAnswer", "errors", "correctSolutions"],
            },
        },
    },
    "required": ["overallScore", "teacherFeedback", "areaOfImprovement", "results"],
}


def parse_teacher_key(pdf_buffer: bytes, mime_type: str) -> TeacherSolution:
    """
    Calls the Gemini API to parse a teacher's answer key PDF.

    Args:
        pdf_buffer: The PDF file bytes.
        mime_type: The mime type of the file.

    Returns:
        A TeacherSolution object with structured data.

    Raises:
        Exception: If the AI fails to parse the document.
    """
    print("Starting server-side AI parsing of teacher key...")

    try:
        # Encode PDF to base64
        base64_file = base64.standard_b64encode(pdf_buffer).decode("utf-8")

        # Create the prompt
        prompt = """You are an AI assistant for teachers. Your task is to analyze the provided document (a homework answer key) and extract all questions and their solutions into a structured JSON format. The document may contain text in English and Hebrew, as well as mathematical equations. Identify the question number, the page number it appears on, and break down each question into its parts (e.g., 'a', 'b', 'א', 'ב'). For each part, extract the detailed step-by-step solution and the final concise answer. Provide both English and Hebrew versions if available; if a language is not present for a field, provide an empty string. Adhere strictly to the provided JSON schema."""

        # Call the Gemini API
        model = genai.GenerativeModel(
            "models/gemini-2.5-flash",
            generation_config=genai.GenerationConfig(
                response_mime_type="application/json",
                response_schema=TEACHER_SOLUTION_SCHEMA,
            )
        )
        response = model.generate_content([
            {
                "mime_type": mime_type,
                "data": base64_file
            },
            prompt
        ])

        # Parse the response
        json_string = response.text
        if not json_string:
            raise ValueError("Empty response from Gemini API")

        parsed_data = json.loads(json_string)
        parsed_solution = TeacherSolution.from_dict(parsed_data)
        print("AI Parsing complete.")
        return parsed_solution

    except json.JSONDecodeError as e:
        print(f"Error parsing JSON from Gemini API: {e}")
        raise Exception("The AI failed to parse the document.")
    except Exception as e:
        print(f"Error calling Gemini API for parsing: {e}")
        raise Exception("The AI failed to parse the document.")


def grade_student_submission(
    student_pdf_buffer: bytes, mime_type: str, teacher_key: TeacherSolution
) -> GradingReport:
    """
    Calls the Gemini API to grade a student's submission.

    Args:
        student_pdf_buffer: The handwritten PDF buffer from the student.
        mime_type: The mime type of the student's file.
        teacher_key: The structured answer key.

    Returns:
        A GradingReport object with detailed grading information.

    Raises:
        Exception: If the AI fails to grade the submission.
    """
    print("Starting server-side AI grading of student submission...")

    try:
        # Encode student PDF to base64
        base64_student_file = base64.standard_b64encode(student_pdf_buffer).decode("utf-8")

        # Convert teacher key to JSON string
        teacher_key_string = json.dumps(teacher_key.to_dict(), indent=2)

        # Create the prompt
        prompt = f"""You are an expert AI grading assistant. You will be given a student's handwritten homework submission (as a document) and the teacher's structured answer key (as a JSON object). Your tasks are:
1.  Perform OCR on the student's submission to transcribe their answers for each question.
2.  Compare the student's methodology and final answer for each part of each question against the teacher's key provided below.
3.  Pinpoint the exact steps where errors occurred.
4.  Generate constructive, step-by-step feedback explaining the error and demonstrating the correct process.
5.  Assign an overall score out of 100 based on accuracy and methodology. Deduct points reasonably for errors.
6.  Provide a qualitative summary of the student's performance and suggest areas for improvement.
7.  Output the final results in the required JSON format. Be precise and encouraging in your feedback.

Here is the teacher's answer key:
{teacher_key_string}"""

        # Call the Gemini API
        model = genai.GenerativeModel(
            "models/gemini-2.5-flash",
            generation_config=genai.GenerationConfig(
                response_mime_type="application/json",
                response_schema=GRADING_REPORT_SCHEMA,
            )
        )
        response = model.generate_content([
            {
                "mime_type": mime_type,
                "data": base64_student_file
            },
            prompt
        ])

        # Parse the response
        json_string = response.text
        if not json_string:
            raise ValueError("Empty response from Gemini API")

        parsed_data = json.loads(json_string)
        grading_report = GradingReport.from_dict(parsed_data)
        print("AI Grading complete.")
        return grading_report

    except json.JSONDecodeError as e:
        print(f"Error parsing JSON from Gemini API: {e}")
        raise Exception("The AI failed to grade the submission.")
    except Exception as e:
        print(f"Error calling Gemini API for grading: {e}")
        raise Exception("The AI failed to grade the submission.")
