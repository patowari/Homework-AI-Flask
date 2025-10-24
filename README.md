# AI Grader Backend (Flask/Python)

This is the Python Flask backend for the AI Grader application. It provides a RESTful API to process PDF documents using the Google Gemini API.

## Features

-   **Parse Answer Keys**: Upload a teacher's answer key in PDF format and receive a structured JSON output.
-   **Grade Submissions**: Upload a student's handwritten homework PDF along with the parsed answer key to get a detailed grading report.
-   **Service Status**: Endpoints to check the health of the server and its dependencies.
-   **Gemini API Test**: An endpoint to verify connectivity with the Google Gemini API models.

---

## Setup and Installation

### Prerequisites

-   [Python](https://www.python.org/) (v3.9 or later recommended)
-   A Google Gemini API Key. You can get one from [Google AI Studio](https://aistudio.google.com/app/apikey).
-   A virtual environment tool (venv or virtualenv)

### Steps

1.  **Clone the Repository**
    If you haven't already, clone the project to your local machine.

2.  **Navigate to the Backend Directory**
    ```sh
    cd tapuze-AI-evaluation-backend-flask
    ```

3.  **Create a Virtual Environment**
    ```sh
    python -m venv venv
    ```

4.  **Activate the Virtual Environment**
    
    **Windows (PowerShell):**
    ```sh
    .\venv\Scripts\Activate.ps1
    ```

    **Windows (Command Prompt):**
    ```sh
    venv\Scripts\activate
    ```

    **macOS/Linux:**
    ```sh
    source venv/bin/activate
    ```

5.  **Install Dependencies**
    ```sh
    pip install -r requirements.txt
    ```

6.  **Configure Environment Variables**
    -   Create a `.env` file by copying the example file:
        ```sh
        cp .env.example .env
        ```
        Or on Windows PowerShell:
        ```sh
        Copy-Item .env.example .env
        ```
    -   Open the `.env` file and replace `YOUR_GEMINI_API_KEY_HERE` with your actual Google Gemini API key:
        ```env
        API_KEY="AIzaSy...your...key"
        PORT=3001
        FLASK_ENV=development
        ```

7.  **Run the Development Server**
    ```sh
    python run.py
    ```

    You should see the following output in your terminal, indicating the server is running:
    ```
    🚀 AI Grader backend listening at http://localhost:3001
    ✓ API_KEY is configured.
    ```

---

## API Endpoints & Postman Guide

You can use a tool like [Postman](https://www.postman.com/) to test the API endpoints.

### Health Check

-   **URL**: `http://localhost:3001/`
-   **Method**: `GET`
-   **Description**: A simple endpoint to confirm that the server is running.

**Response:**
```json
{
    "message": "AI Grader Backend API is running!",
    "status": "healthy",
    "timestamp": "2025-10-24T10:30:45.123456",
    "version": "1.0.0"
}
```

### Service Status

-   **URL**: `http://localhost:3001/status`
-   **Method**: `GET`
-   **Description**: Provides a detailed status of the server, including loaded services and environment configuration.

**Response:**
```json
{
    "server": "running",
    "services": {
        "geminiService": "loaded"
    },
    "environment": {
        "pythonVersion": "3.11.5",
        "platform": "Windows",
        "geminiApiKey": "configured"
    },
    "timestamp": "2025-10-24T10:30:45.123456"
}
```

### Test Gemini Connectivity

-   **URL**: `http://localhost:3001/test-gemini`
-   **Method**: `GET`
-   **Description**: Tests the connection to the Gemini API models and reports which ones are accessible with your API key.

**Response:**
```json
{
    "geminiApiKey": "configured",
    "totalModelsTested": 2,
    "availableModels": 2,
    "results": [
        {
            "model": "gemini-2.5-flash",
            "status": "available",
            "response": "yes",
            "success": true
        },
        {
            "model": "gemini-2.5-pro",
            "status": "available",
            "response": "yes",
            "success": true
        }
    ],
    "recommendation": "✅ Gemini API is working! 2 models available."
}
```

---

### 1. Parse Teacher's Answer Key

This endpoint processes the teacher's answer key PDF and returns a structured JSON.

-   **URL**: `http://localhost:3001/api/parse-key`
-   **Method**: `POST`
-   **Body**: `form-data`

#### How to test with Postman:

1.  Create a new `POST` request to `http://localhost:3001/api/parse-key`.
2.  Go to the **Body** tab and select the **form-data** option.
3.  In the `KEY` column, enter `pdf`.
4.  As you type, a dropdown will appear to the right of the key name. Click it and change the type from `Text` to **`File`**.
5.  In the `VALUE` column, a "Select Files" button will appear. Click it and upload your teacher's answer key PDF.
6.  Click **Send**.

**Successful Response (200 OK):**
You will receive a JSON object representing the structured answer key. **Copy this entire JSON response**, as you will need it for the next step.

```json
{
    "overallScore": 100,
    "solutions": [
        {
            "questionNumber": 1,
            "pageNumber": 1,
            "parts": [
                {
                    "partLabel": "a",
                    "solution": {
                        "hebrew": "פתרון מפורט בעברית",
                        "english": "Detailed solution in English"
                    },
                    "answer": {
                        "hebrew": "תשובה סופית בעברית",
                        "english": "Final answer in English"
                    }
                }
            ]
        }
    ]
}
```

---

### 2. Grade Student's Submission

This endpoint takes the student's PDF and the JSON from the previous step to generate a grading report.

-   **URL**: `http://localhost:3001/api/grade-submission`
-   **Method**: `POST`
-   **Body**: `form-data`

#### How to test with Postman:

1.  Create a new `POST` request to `http://localhost:3001/api/grade-submission`.
2.  Go to the **Body** tab and select the **form-data** option.
3.  Create the first row:
    -   **KEY**: `studentPdf`
    -   Change the type to **`File`**.
    -   **VALUE**: Upload the student's handwritten homework PDF.
4.  Create the second row:
    -   **KEY**: `teacherKey`
    -   Leave the type as `Text`.
    -   **VALUE**: **Paste the entire JSON output** you copied from the `/api/parse-key` response.
5.  Click **Send**.

**Successful Response (200 OK):**
You will receive a detailed JSON grading report.

```json
{
    "overallScore": 78,
    "teacherFeedback": "Good effort overall...",
    "areaOfImprovement": "Focus on double-checking your calculations...",
    "results": [
        {
            "questionNumber": 1,
            "pageNumber": 1,
            "yourAnswer": {
                "a": "Your answer text",
                "b": "Your answer text"
            },
            "errors": "Error description",
            "correctSolutions": {
                "a": "Correct solution",
                "b": "Correct solution"
            }
        }
    ]
}
```

---

## Project Structure

```
tapuze-AI-evaluation-backend-flask/
├── app/
│   ├── __init__.py              # Flask app factory
│   ├── routes.py                # Flask routes and endpoints
│   ├── types.py                 # Data models and type definitions
│   └── services/
│       ├── __init__.py
│       └── gemini_service.py    # Gemini API integration
├── run.py                       # Entry point
├── requirements.txt             # Python dependencies
├── .env.example                 # Example environment variables
├── .gitignore                   # Git ignore rules
└── README.md                    # This file
```

---

## Converting from Node.js to Python/Flask

This project is a direct port from the original Node.js/Express application. Here are the key mapping:

### Dependencies

| Node.js        | Python           |
|---|---|
| express        | Flask            |
| cors           | Flask-CORS       |
| dotenv         | python-dotenv    |
| @google/genai  | google-genai     |
| multer         | Werkzeug         |
| TypeScript     | Python native    |

### Structure Mapping

| Node.js           | Python                 |
|---|---|
| server.ts         | run.py + app/__init__.py |
| types.ts          | app/types.py            |
| geminiService.ts  | app/services/gemini_service.py |

### Key Differences

1. **Async/Await**: Python uses the same async/await pattern (compatible with google-genai SDK)
2. **Type System**: Python uses dataclasses instead of TypeScript interfaces
3. **Module System**: Python packages instead of npm modules
4. **Environment Loading**: `python-dotenv` instead of `dotenv` package

---

## Troubleshooting

### Issue: `ModuleNotFoundError: No module named 'google'`
**Solution**: Make sure you've installed the dependencies:
```sh
pip install -r requirements.txt
```

### Issue: `API_KEY not configured`
**Solution**: Ensure your `.env` file contains a valid API_KEY:
```sh
cat .env
```

### Issue: `Connection refused` when testing Gemini
**Solution**: Check your internet connection and API key validity. Test with:
```sh
python run.py
# Then visit http://localhost:3001/test-gemini
```

### Issue: Port already in use
**Solution**: Change the port in `.env`:
```env
PORT=3002
```

---

## Development

To run in development mode with auto-reload:
```sh
python run.py
```

To run in production mode:
```sh
FLASK_ENV=production python run.py
```

---

## API Documentation

All endpoints return JSON responses with appropriate HTTP status codes:

-   `200 OK`: Successful request
-   `400 Bad Request`: Missing or invalid parameters
-   `500 Internal Server Error`: Server-side error
-   `503 Service Unavailable`: API key not configured or service not available

---

## License

This project is part of the TAPUZE AI Evaluation suite.
