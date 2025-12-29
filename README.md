# AI PowerPoint Generator

An AI-powered web application that generates and improves PowerPoint presentations from Word documents or existing PPT files using OpenAI GPT-4.

## Features

- **Document Upload**: Drag-and-drop interface for Word (.docx) and PowerPoint (.pptx) files
- **AI Analysis**: Automatic content analysis and structure understanding
- **Intelligent Planning**: AI generates detailed slide-by-slide outlines
- **Interactive Refinement**: Chat with AI to discuss and modify the presentation plan
- **Automated Generation**: Creates professional PowerPoint presentations with clean templates
- **Iterative Improvement**: Return anytime to refine and regenerate presentations

## Tech Stack

### Backend
- **Framework**: FastAPI (Python)
- **AI**: OpenAI GPT-4 API
- **Document Processing**: python-docx, python-pptx
- **Package Management**: uv

### Frontend
- **Framework**: React 18 with TypeScript
- **Build Tool**: Vite
- **Styling**: Tailwind CSS
- **HTTP Client**: Axios

## Project Structure

```
ppt-generator/
├── backend/                      # FastAPI backend
│   ├── app.py                    # Main application
│   ├── config/                   # Configuration
│   │   ├── settings.py           # Environment settings
│   │   └── models.py             # Pydantic models
│   ├── modules/                  # Core business logic
│   │   ├── document_processor.py # Parse documents
│   │   ├── ai_agent.py           # OpenAI integration
│   │   └── slide_generator.py    # Create PowerPoint files
│   ├── utils/                    # Utility functions
│   ├── data/                     # Storage (gitignored)
│   │   ├── uploads/              # Uploaded documents
│   │   ├── outputs/              # Generated presentations
│   │   └── templates/            # PPT templates
│   ├── requirements.txt          # Python dependencies
│   └── .env.example              # Environment template
│
└── frontend/                     # React frontend
    ├── src/
    │   ├── App.tsx               # Main app
    │   ├── components/           # React components
    │   ├── services/             # API client
    │   └── types/                # TypeScript types
    └── package.json

```

## Installation

### Prerequisites

- Python 3.12+
- Node.js 18+
- uv (Python package manager)
- OpenAI API key

### Backend Setup

1. **Navigate to backend directory**:
   ```bash
   cd ppt-generator/backend
   ```

2. **Create virtual environment and install dependencies**:
   ```bash
   uv venv
   source .venv/bin/activate  # On Windows: .venv\Scripts\activate
   uv pip install -r requirements.txt
   ```

3. **Configure environment variables**:
   ```bash
   cp .env.example .env
   # Edit .env and add your OpenAI API key
   ```

4. **Run the backend server**:
   ```bash
   python app.py
   # Or use uvicorn directly:
   uvicorn app:app --reload --port 8000
   ```

   The API will be available at `http://localhost:8000`

   API documentation: `http://localhost:8000/docs`

### Frontend Setup

1. **Navigate to frontend directory**:
   ```bash
   cd ppt-generator/frontend
   ```

2. **Install dependencies**:
   ```bash
   npm install
   ```

3. **Create environment file**:
   ```bash
   # Create .env file with:
   VITE_API_URL=http://localhost:8000
   ```

4. **Run the development server**:
   ```bash
   npm run dev
   ```

   The app will be available at `http://localhost:5173`

## Usage Workflow

1. **Upload Documents**: Upload Word or PowerPoint files through the web interface

2. **Analysis**: AI analyzes content and provides:
   - Document summary
   - Key topics
   - Suggested slide count
   - Document structure

3. **Generate Plan**: AI creates a detailed slide-by-slide outline with:
   - Slide titles
   - Content outlines
   - Layout suggestions
   - Presenter notes

4. **Discuss & Refine**: Chat with AI to:
   - Ask questions about the plan
   - Request changes to specific slides
   - Add or remove content
   - Adjust the flow

5. **Generate Presentation**: AI creates the PowerPoint file with:
   - Professional templates
   - Detailed content
   - Presenter notes

6. **Download & Review**: Download the presentation and review with your team

7. **Iterate**: Return to refine and regenerate as needed

## API Endpoints

### Health Check
- `GET /api/health` - Check API status

### Document Operations
- `POST /api/documents/upload` - Upload document
- `POST /api/documents/{id}/analyze` - Analyze document

### Planning
- `POST /api/projects/{id}/generate-plan` - Generate slide plan
- `POST /api/projects/{id}/chat` - Chat about plan

### Generation
- `POST /api/projects/{id}/generate-slides` - Generate PowerPoint
- `GET /api/generations/{id}/status` - Check generation status
- `GET /api/files/{id}/download` - Download generated file

## Configuration

### Environment Variables

See `.env.example` for all available configuration options:

```bash
# Required
OPENAI_API_KEY=sk-...

# Optional (with defaults)
OPENAI_MODEL=gpt-4-turbo-preview
MAX_UPLOAD_SIZE_MB=10
MAX_SLIDES_PER_PRESENTATION=50
BACKEND_PORT=8000
```

## Cost Estimation

**Per Presentation (15 slides)**:
- Document Analysis: ~$0.02
- Plan Generation: ~$0.05
- Content Generation: ~$0.30
- Chat (5 messages): ~$0.03
- **Total: ~$0.40**

## Architecture

```
User Browser (React)
    ↓ HTTP/REST
FastAPI Backend
    ↓
┌─────────────┬──────────────┬───────────────┐
│  Document   │   AI Agent   │    Slide      │
│  Processor  │   (GPT-4)    │  Generator    │
└─────────────┴──────────────┴───────────────┘
    ↓              ↓              ↓
File Storage   OpenAI API    Generated PPTs
```

## Development

### Running Tests
```bash
cd backend
pytest
```

### Code Style
- Python: Follow PEP 8, use type hints
- TypeScript: Use strict mode, prefer functional components
- All code includes comprehensive docstrings and comments

### Logging
- Backend logs to console (INFO level by default)
- Check logs for debugging: `tail -f backend/app.log`

## Troubleshooting

### "OPENAI_API_KEY not found"
- Ensure you've created `.env` file in backend directory
- Copy from `.env.example` and add your API key

### "Module not found" errors
- Activate virtual environment: `source .venv/bin/activate`
- Reinstall dependencies: `uv pip install -r requirements.txt`

### Frontend can't connect to backend
- Ensure backend is running on port 8000
- Check CORS settings in `config/settings.py`
- Verify `VITE_API_URL` in frontend `.env`

### Generated PPT is empty
- Check backend logs for errors
- Verify OpenAI API key is valid and has credits
- Ensure document was analyzed successfully before generation

## Future Enhancements

- [ ] Support for custom PPT templates
- [ ] Chart and diagram generation from data
- [ ] Image extraction and inclusion from source documents
- [ ] Multiple document combination
- [ ] PDF export option
- [ ] Presentation preview before download
- [ ] User authentication and project history
- [ ] Docker deployment
- [ ] Cloud storage integration

## License

MIT License

## Contributing

Contributions welcome! Please:
1. Fork the repository
2. Create a feature branch
3. Make your changes with tests
4. Submit a pull request

## Support

For issues and questions:
- Check the troubleshooting section
- Review API documentation at `/docs`
- Open an issue on GitHub

---

**Built with**: FastAPI, React, OpenAI GPT-4, python-pptx

Generated with care using modern web technologies and AI.
