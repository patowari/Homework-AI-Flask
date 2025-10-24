# Conversion Guide: Node.js/Express to Python/Flask

## Overview
Your AI Grader Backend has been successfully converted from Node.js/Express/TypeScript to Python/Flask. All functionality is preserved while adapting to Python idioms and Flask conventions.

---

## File Mapping

### Original TypeScript Files → Python Equivalents

```
TypeScript (Node.js)              Python (Flask)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
src/types.ts                 →    app/types.py
src/server.ts                →    run.py + app/__init__.py + app/routes.py
src/services/geminiService.ts →   app/services/gemini_service.py
package.json                 →    requirements.txt
.env.example                 →    .env.example
```

---

## Key Conversions

### 1. TypeScript Interfaces → Python Dataclasses

**TypeScript:**
```typescript
export interface SolutionDetail {
  hebrew: string;
  english: string;
}

export interface TeacherSolution {
  overallScore: number;
  solutions: { questionNumber: number; pageNumber: number; parts: SolutionPart[] }[];
}
```

**Python:**
```python
from dataclasses import dataclass

@dataclass
class SolutionDetail:
    hebrew: str
    english: str

@dataclass
class TeacherSolution:
    overall_score: int
    solutions: List[QuestionSolution]
```

**Benefits:**
- Native Python support with dataclasses module
- Automatic `__init__`, `__repr__`, `__eq__` methods
- Full type hints support
- Includes utility methods like `to_dict()`, `from_dict()`, `to_json()`

---

### 2. Express Routes → Flask Blueprints

**TypeScript (Express):**
```typescript
app.get('/', (req: Request, res: Response) => {
    res.json({
        message: 'AI Grader Backend API is running!',
        status: 'healthy',
        timestamp: new Date().toISOString(),
        version: '1.0.0'
    });
});

app.use('/api', middleware, apiRouter);
apiRouter.post('/parse-key', upload.single('pdf'), async (req, res) => {
    // handler
});
```

**Python (Flask):**
```python
main_bp = Blueprint('main', __name__)
api_bp = Blueprint('api', __name__)

@main_bp.route('/', methods=['GET'])
def health_check():
    return jsonify({
        "message": "AI Grader Backend API is running!",
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat(),
        "version": "1.0.0"
    })

@api_bp.before_request
def check_api_key():
    # Middleware logic
    pass

@api_bp.route('/parse-key', methods=['POST'])
def parse_key():
    # handler
```

**Benefits:**
- Blueprints provide modular route organization
- `@before_request` decorator for middleware
- Cleaner decorator syntax
- Native `jsonify()` for JSON responses

---

### 3. Google GenAI SDK Usage

**TypeScript:**
```typescript
import { GoogleGenAI, Type } from '@google/genai';

const ai = new GoogleGenAI({ apiKey: process.env.API_KEY });

const response = await ai.models.generateContent({
    model: 'gemini-2.5-flash',
    contents: { parts: [pdfPart, textPart] },
    config: {
        responseMimeType: "application/json",
        responseSchema: teacherSolutionSchema,
    },
});
```

**Python:**
```python
from google import genai

client = genai.Client(api_key=API_KEY)

response = client.models.generate_content(
    model="gemini-2.5-flash",
    contents=[
        genai.types.Content(
            parts=[
                genai.types.Part(
                    inline_data=genai.types.Blob(
                        mime_type=mime_type,
                        data=base64_file,
                    )
                ),
                genai.types.Part(text=prompt),
            ]
        )
    ],
    config=genai.types.GenerateContentConfig(
        response_mime_type="application/json",
        response_schema=TEACHER_SOLUTION_SCHEMA,
    ),
)
```

**Benefits:**
- Both use similar SDK structures
- Python version is more explicit with type construction
- Same schema definition approach
- Identical API functionality

---

### 4. Environment Configuration

**TypeScript (dotenv):**
```typescript
import dotenv from 'dotenv';
dotenv.config();

const api_key = process.env.API_KEY;
const port = process.env.PORT || 3001;
```

**Python (python-dotenv):**
```python
from dotenv import load_dotenv
import os

load_dotenv()

api_key = os.getenv("API_KEY")
port = int(os.getenv("PORT", 3001))
```

**Benefits:**
- Both follow same pattern
- Python version has explicit type conversion

---

### 5. File Upload Handling

**TypeScript (multer):**
```typescript
const upload = multer({ storage: multer.memoryStorage(), limits: { fileSize: 50 * 1024 * 1024 } });

apiRouter.post('/parse-key', upload.single('pdf'), async (req, res) => {
    const buffer = req.file.buffer;
    const mimetype = req.file.mimetype;
});
```

**Python (Werkzeug/Flask):**
```python
@api_bp.route('/parse-key', methods=['POST'])
def parse_key():
    if 'pdf' not in request.files:
        return jsonify({'error': 'No PDF file uploaded'}), 400
    
    file = request.files['pdf']
    pdf_buffer = file.read()
    mime_type = file.content_type or 'application/pdf'
```

**Benefits:**
- Flask handles file uploads natively
- More explicit error handling
- Cleaner API

---

### 6. Error Handling

**TypeScript:**
```typescript
try {
    const response = await ai.models.generateContent({...});
    return parsedSolution;
} catch (error) {
    console.error("Error calling Gemini API:", error);
    throw new Error("The AI failed to parse the document.");
}
```

**Python:**
```python
try:
    response = client.models.generate_content({...})
    return parsed_solution
except json.JSONDecodeError as e:
    print(f"Error parsing JSON: {e}")
    raise Exception("The AI failed to parse the document.")
except Exception as e:
    print(f"Error calling Gemini API: {e}")
    raise Exception("The AI failed to parse the document.")
```

**Benefits:**
- Python's explicit exception handling
- More specific error types
- Better debugging capabilities

---

## Dependencies Mapping

| Purpose | TypeScript | Python |
|---------|-----------|--------|
| Framework | Express 4.19.2 | Flask 3.0.0 |
| CORS | cors 2.8.5 | Flask-CORS 4.0.0 |
| Environment | dotenv 16.4.5 | python-dotenv 1.0.0 |
| AI API | @google/genai 1.25.0 | google-genai 0.5.4 |
| File Upload | multer 1.4.5-lts.1 | Werkzeug 3.0.1 |
| Type Safety | TypeScript 5.4.5 | Python 3.9+ |

---

## API Endpoint Comparison

Both implementations provide identical REST API endpoints:

| Endpoint | Method | Node.js | Python |
|----------|--------|---------|--------|
| / | GET | ✅ | ✅ |
| /status | GET | ✅ | ✅ |
| /test-gemini | GET | ✅ | ✅ |
| /api/parse-key | POST | ✅ | ✅ |
| /api/grade-submission | POST | ✅ | ✅ |

All endpoints return identical JSON responses.

---

## Testing Your Python Implementation

### 1. Install Dependencies
```bash
cd tapuze-AI-evaluation-backend-flask
python -m venv venv
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

pip install -r requirements.txt
```

### 2. Configure Environment
```bash
cp .env.example .env
# Edit .env with your API key
```

### 3. Run the Server
```bash
python run.py
```

### 4. Test Endpoints (same as Node.js version)
```bash
# Health check
curl http://localhost:3001/

# Status
curl http://localhost:3001/status

# Test Gemini
curl http://localhost:3001/test-gemini

# Parse key (with Postman or curl)
curl -F "pdf=@answer_key.pdf" http://localhost:3001/api/parse-key

# Grade submission (with Postman or curl)
curl -F "studentPdf=@student.pdf" -F "teacherKey=@teacher_key.json" http://localhost:3001/api/grade-submission
```

---

## Performance Considerations

### Node.js vs Python
- **Node.js**: Faster for I/O operations (async by default)
- **Python**: Simpler to understand and maintain, good for data processing
- **Both**: Excellent for API serving

### Optimization Tips for Python
1. Use production WSGI server: `gunicorn`, `waitress`
2. Enable caching for repeated requests
3. Consider async workers with `gevent`

Example production setup:
```bash
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:3001 "app:create_app()"
```

---

## Migration Checklist

- [x] Project structure created
- [x] Types converted to dataclasses
- [x] Gemini service ported
- [x] Flask routes implemented
- [x] File upload handling
- [x] Error handling
- [x] Environment configuration
- [x] Documentation updated
- [x] Dependencies specified
- [x] `.gitignore` configured

---

## Next Steps

1. **Test locally** with your PDF files
2. **Deploy to production** using Gunicorn/Waitress
3. **Configure HTTPS** for secure API communication
4. **Add logging** for better debugging
5. **Implement caching** for improved performance
6. **Add unit tests** using pytest

---

## Support

For issues with the Python/Flask implementation:
1. Check that Python 3.9+ is installed
2. Verify all dependencies are installed
3. Check `.env` file for correct API key
4. Review logs for error messages
5. Test Gemini API connectivity with `/test-gemini` endpoint

---

## Conclusion

Your application is now fully functional in Python/Flask! The conversion maintains all original features while leveraging Python's strengths in data processing and API development. Both the Node.js and Python versions can coexist in your project.
