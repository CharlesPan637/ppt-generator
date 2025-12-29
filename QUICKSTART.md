# Quick Start Guide

## Prerequisites

- Python 3.12+
- Node.js 18+
- OpenAI API key (get from https://platform.openai.com/api-keys)

## Backend Setup (5 minutes)

1. **Navigate to backend directory**:
   ```bash
   cd ppt-generator/backend
   ```

2. **Create .env file**:
   ```bash
   cp .env.example .env
   # Edit .env and add your OPENAI_API_KEY
   nano .env  # or use any text editor
   ```

3. **Create virtual environment and install dependencies**:
   ```bash
   uv venv
   source .venv/bin/activate
   uv pip install -r requirements.txt
   ```

4. **Run the server**:
   ```bash
   python app.py
   ```

   API will be at: http://localhost:8000

   API docs at: http://localhost:8000/docs

## Frontend Setup (3 minutes)

1. **Open a new terminal and navigate to frontend**:
   ```bash
   cd ppt-generator/frontend
   ```

2. **Create .env file**:
   ```bash
   cp .env.example .env
   ```

3. **Install dependencies**:
   ```bash
   npm install
   ```

4. **Run the dev server**:
   ```bash
   npm run dev
   ```

   App will be at: http://localhost:5173

## Usage

1. Open http://localhost:5173 in your browser
2. Upload a Word (.docx) or PowerPoint (.pptx) file
3. Review AI analysis
4. Generate slide plan
5. Chat with AI to refine the plan
6. Generate PowerPoint presentation
7. Download and enjoy!

## Troubleshooting

### Backend won't start
- Check OPENAI_API_KEY is set in backend/.env
- Ensure virtual environment is activated
- Run `uv pip install -r requirements.txt` again

### Frontend won't start
- Run `npm install` again
- Check Node.js version (need 18+)

### Can't upload files
- Ensure backend is running on port 8000
- Check browser console for errors

### Generation fails
- Check backend logs for errors
- Verify OpenAI API key is valid
- Ensure you have OpenAI API credits

## Next Steps

- Read the main README.md for detailed information
- Check API documentation at http://localhost:8000/docs
- Customize templates in backend/data/templates/
- Modify styling in frontend/src/index.css

## Support

- Backend logs: Check terminal where backend is running
- Frontend logs: Check browser developer console (F12)
- API errors: Check http://localhost:8000/docs for endpoint details
