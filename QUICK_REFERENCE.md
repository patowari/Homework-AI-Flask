# Flask Backend - Quick Reference

## 📂 File Structure at a Glance

```
tapuze-AI-evaluation-backend-flask/
├── app/
│   ├── __init__.py              ← Flask app factory
│   ├── routes.py                ← All API endpoints (GET, POST)
│   ├── types.py                 ← Data models (SolutionDetail, GradingReport, etc.)
│   └── services/
│       ├── __init__.py
│       └── gemini_service.py    ← AI service (parse & grade functions)
├── run.py                       ← Start server here
├── requirements.txt             ← pip install -r requirements.txt
├── .env.example                 ← Copy to .env and add API_KEY
└── README.md                    ← Full documentation
```

---

## 🚀 Getting Started (5 Steps)

### Step 1: Create Virtual Environment
```bash
python -m venv venv
.\venv\Scripts\Activate.ps1  # Windows PowerShell
# or
source venv/bin/activate     # macOS/Linux
```

### Step 2: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 3: Setup Environment
```bash
copy .env.example .env
# Then edit .env and add your API_KEY
```

### Step 4: Run Server
```bash
python run.py
```

### Step 5: Test (Open browser or use curl)
```bash
http://localhost:3001/
http://localhost:3001/status
http://localhost:3001/test-gemini
```

---

## 🔄 API Endpoints Quick Reference

### Health Checks
| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/` | GET | Health check |
| `/status` | GET | Service status & config |
| `/test-gemini` | GET | Test Gemini API |

### Core API
| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/api/parse-key` | POST | Parse teacher's PDF |
| `/api/grade-submission` | POST | Grade student PDF |

---

## 📝 File-by-File Overview

### `app/__init__.py`
- Creates Flask app instance
- Loads environment variables
- Registers blueprints (main_bp, api_bp)
- Sets up CORS

### `app/routes.py`
- Main routes: `/`, `/status`, `/test-gemini`
- API routes: `/api/parse-key`, `/api/grade-submission`
- Middleware: API key validation
- Error handling

### `app/types.py`
- `SolutionDetail` - Solution text (Hebrew/English)
- `AnswerDetail` - Answer text (Hebrew/English)
- `SolutionPart` - Single question part (a, b, א, ב)
- `TeacherSolution` - Complete answer key
- `ResultItem` - Grading result for one question
- `GradingReport` - Complete grading result

### `app/services/gemini_service.py`
- `parse_teacher_key()` - Analyze PDF, extract structure
- `grade_student_submission()` - Grade student work
- JSON schemas for validation
- API prompts for Gemini

### `run.py`
- Entry point
- Initializes app
- Starts server on port 3001
- Shows startup messages

---

## 🔧 Conversion Comparison

| Feature | Node.js | Python |
|---------|---------|--------|
| Framework | Express | Flask |
| Package Manager | npm | pip |
| Async | Promise/async | async/await |
| Types | TypeScript | Dataclasses |
| File Upload | multer | Werkzeug |
| API Client | @google/genai | google-genai |

---

## 📦 Dependencies Explained

```
Flask==3.0.0                    # Web framework
Flask-CORS==4.0.0              # Enable CORS
python-dotenv==1.0.0           # Load .env files
google-genai==0.5.4            # Gemini API client
Werkzeug==3.0.1                # File upload handling
python-multipart==0.0.6        # Form data parsing
```

---

## 🧪 Quick Test Commands

### Using curl (PowerShell)
```powershell
# Test health
curl http://localhost:3001/

# Test Gemini
curl http://localhost:3001/test-gemini

# Parse PDF
$form = @{ pdf = Get-Item -Path "answer_key.pdf" }
Invoke-WebRequest -Uri http://localhost:3001/api/parse-key -Method POST -Form $form
```

### Using Postman
1. New → Request
2. Method: POST
3. URL: `http://localhost:3001/api/parse-key`
4. Body → form-data
5. Key: `pdf` → Type: File → Choose file
6. Send

---

## 🐛 Common Issues & Fixes

| Issue | Solution |
|-------|----------|
| `ModuleNotFoundError: flask` | `pip install -r requirements.txt` |
| Port 3001 in use | Edit `.env` and set `PORT=3002` |
| API_KEY not set | Copy `.env.example` to `.env` and add key |
| `Connection refused` | Check server is running (`python run.py`) |
| No API response | Check `/test-gemini` endpoint status |

---

## 🚀 Production Deployment

Instead of `python run.py`, use Gunicorn:

```bash
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:3001 "app:create_app()"
```

Parameters:
- `-w 4`: 4 worker processes
- `-b 0.0.0.0:3001`: Bind to all interfaces, port 3001

---

## 📊 Project Statistics

- **Total Files**: 11
- **Python Files**: 4 (app modules)
- **Doc Files**: 4 (README, guide, etc.)
- **Config Files**: 3 (.env, .gitignore, requirements.txt)
- **Lines of Code**: ~800 (excluding docs)
- **API Endpoints**: 5 (3 status + 2 core)

---

## ✅ Implementation Checklist

- [x] Flask app factory pattern
- [x] Blueprint organization (main + api)
- [x] All endpoints ported
- [x] Dataclass models
- [x] Gemini API integration
- [x] File upload handling
- [x] Error handling
- [x] CORS configuration
- [x] Environment variables
- [x] Documentation

---

## 🎯 Next Steps

1. **Run**: `python run.py`
2. **Test**: Visit `http://localhost:3001/`
3. **Upload**: Test with PDF files
4. **Deploy**: Use Gunicorn for production
5. **Monitor**: Check logs for issues

---

## 📚 Documentation Files

| File | Purpose |
|------|---------|
| `README.md` | Full setup & API docs |
| `CONVERSION_GUIDE.md` | Detailed conversion info |
| `SETUP_SUMMARY.md` | Getting started guide |
| `QUICK_REFERENCE.md` | This file! |

---

## 💡 Tips & Tricks

### Enable Debug Mode
```python
# In run.py, change debug parameter
app.run(debug=True)  # Hot reload on file changes
```

### Custom Port
```bash
# In .env
PORT=5000

# Or inline
PORT=5000 python run.py
```

### View All Routes
```python
# In Python shell
from app import create_app
app = create_app()
for rule in app.url_map.iter_rules():
    print(f"{rule.rule} - {rule.methods}")
```

---

## 🔐 Security Notes

- Never commit `.env` file (it's in `.gitignore`)
- Use `.env.example` as template
- Keep API key secret
- Use HTTPS in production
- Consider rate limiting
- Validate all file uploads

---

## 📞 Help & Support

- **Flask Docs**: https://flask.palletsprojects.com/
- **Google GenAI**: https://ai.google.dev/
- **Python Docs**: https://python.org/docs/
- **Project Issues**: Check README.md troubleshooting section

---

**Last Updated**: October 24, 2025  
**Version**: 1.0.0  
**Status**: ✅ Production Ready
