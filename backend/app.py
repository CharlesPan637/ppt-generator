"""
FastAPI application for AI PowerPoint Generator.

Main application file with all API endpoints.
"""

from fastapi import FastAPI, UploadFile, File, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from datetime import datetime
import logging
import asyncio
from pathlib import Path
from typing import Dict, Optional
import uuid

from config import settings
from config.models import (
    HealthResponse,
    DocumentUploadResponse,
    DocumentType,
    GenerationStatus,
    AnalysisResponse,
    DocumentAnalysis,
    DocumentStructure,
    PlanRequest,
    PlanResponse,
    SlideOutline,
    ChatRequest,
    ChatResponse,
    ChatMessage,
    GenerateRequest,
    GenerationResponse,
    GenerationStatusResponse,
    ErrorResponse,
)
from modules.document_processor import DocumentProcessor
from modules.ai_agent import AIAgent
from modules.slide_generator import SlideGenerator
from utils import file_utils

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="AI PowerPoint Generator API",
    description="Generate and improve PowerPoint presentations using AI",
    version="1.0.0"
)

# Configure CORS - Allow all origins for development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allow all origins
    allow_credentials=False,  # Must be False when using "*"
    allow_methods=["*"],
    allow_headers=["*"],
)

# In-memory storage for projects, plans, and generations
# In production, use a proper database
projects_db: Dict = {}
documents_db: Dict = {}
plans_db: Dict = {}
generations_db: Dict = {}
conversations_db: Dict = {}


# ============================================================================
# Health Check
# ============================================================================

@app.get("/api/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint."""
    return HealthResponse(
        status="healthy",
        version="1.0.0",
        timestamp=datetime.now().isoformat()
    )


# ============================================================================
# Document Upload and Analysis
# ============================================================================

@app.post("/api/documents/upload", response_model=DocumentUploadResponse)
async def upload_document(file: UploadFile = File(...)):
    """
    Upload a Word or PowerPoint document.

    Args:
        file: Uploaded file (.docx or .pptx)

    Returns:
        Document metadata including document_id
    """
    # Validate file type
    if not file_utils.validate_file_type(file.filename):
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported file type. Supported types: {settings.SUPPORTED_FILE_TYPES}"
        )

    # Read file content
    content = await file.read()

    # Check file size
    size_mb = len(content) / (1024 * 1024)
    if size_mb > settings.MAX_UPLOAD_SIZE_MB:
        raise HTTPException(
            status_code=400,
            detail=f"File too large. Maximum size: {settings.MAX_UPLOAD_SIZE_MB}MB"
        )

    # Generate IDs
    document_id = file_utils.generate_file_id()
    project_id = file_utils.generate_file_id()

    # Save file
    try:
        file_path = file_utils.save_uploaded_file(content, file.filename, document_id)

        # Store document metadata
        extension = file_utils.get_file_extension(file.filename)
        doc_type = extension[1:]  # Remove the dot

        documents_db[document_id] = {
            "document_id": document_id,
            "filename": file.filename,
            "file_path": str(file_path),
            "size_mb": size_mb,
            "type": doc_type,
            "status": GenerationStatus.UPLOADED,
            "project_id": project_id,
            "upload_time": datetime.now().isoformat()
        }

        # Create project
        projects_db[project_id] = {
            "project_id": project_id,
            "document_ids": [document_id],
            "created_at": datetime.now().isoformat()
        }

        logger.info(f"Document uploaded: {document_id}, project: {project_id}")

        return DocumentUploadResponse(**documents_db[document_id])

    except Exception as e:
        logger.error(f"Error uploading document: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to upload document: {str(e)}")


@app.post("/api/documents/{document_id}/analyze", response_model=AnalysisResponse)
async def analyze_document(document_id: str):
    """
    Analyze document content using AI.

    Args:
        document_id: ID of uploaded document

    Returns:
        Analysis results including summary and suggested slide count
    """
    # Get document from database
    if document_id not in documents_db:
        raise HTTPException(status_code=404, detail="Document not found")

    document = documents_db[document_id]
    file_path = Path(document["file_path"])

    if not file_path.exists():
        raise HTTPException(status_code=404, detail="Document file not found")

    try:
        # Update status
        documents_db[document_id]["status"] = GenerationStatus.ANALYZING

        # Parse document
        doc_processor = DocumentProcessor()
        doc_type = document["type"]

        if doc_type == "docx":
            parsed_doc = doc_processor.parse_word_document(file_path)
        elif doc_type == "pptx":
            parsed_doc = doc_processor.parse_pptx_document(file_path)
        else:
            raise HTTPException(status_code=400, detail=f"Unsupported document type: {doc_type}")

        # Extract structure
        doc_structure = doc_processor.extract_structure(parsed_doc, doc_type)

        # Analyze with AI
        ai_agent = AIAgent()
        analysis_result = ai_agent.analyze_document(
            parsed_doc["text"],
            doc_structure
        )

        # Store analysis
        analysis = DocumentAnalysis(
            summary=analysis_result["summary"],
            key_topics=analysis_result["key_topics"],
            word_count=parsed_doc["word_count"],
            suggested_slide_count=analysis_result["suggested_slide_count"],
            document_structure=DocumentStructure(**analysis_result["document_structure"])
        )

        documents_db[document_id]["analysis"] = analysis.dict()
        documents_db[document_id]["parsed_content"] = parsed_doc["text"]
        documents_db[document_id]["status"] = GenerationStatus.ANALYZED

        logger.info(f"Document analyzed: {document_id}")

        return AnalysisResponse(
            document_id=document_id,
            analysis=analysis,
            status=GenerationStatus.ANALYZED
        )

    except Exception as e:
        logger.error(f"Error analyzing document: {e}")
        documents_db[document_id]["status"] = GenerationStatus.FAILED
        raise HTTPException(status_code=500, detail=f"Failed to analyze document: {str(e)}")


# ============================================================================
# Planning
# ============================================================================

@app.post("/api/projects/{project_id}/generate-plan", response_model=PlanResponse)
async def generate_plan(project_id: str, request: PlanRequest):
    """
    Generate presentation plan using AI.

    Args:
        project_id: Project ID
        request: Plan generation request

    Returns:
        Generated plan with slide outlines
    """
    # Validate project exists
    if project_id not in projects_db:
        raise HTTPException(status_code=404, detail="Project not found")

    # Validate all documents exist and are analyzed
    for doc_id in request.document_ids:
        if doc_id not in documents_db:
            raise HTTPException(status_code=404, detail=f"Document {doc_id} not found")
        if "analysis" not in documents_db[doc_id]:
            raise HTTPException(status_code=400, detail=f"Document {doc_id} not analyzed yet")

    try:
        # Get first document's analysis (for simplicity, using first doc only)
        # In production, could merge multiple document analyses
        doc_id = request.document_ids[0]
        analysis = documents_db[doc_id]["analysis"]

        # Generate plan with AI
        ai_agent = AIAgent()
        plan_result = ai_agent.generate_plan(
            document_analysis=analysis,
            user_requirements=request.user_requirements,
            target_audience=request.target_audience,
            slide_count_preference=request.slide_count_preference
        )

        # Generate plan ID
        plan_id = file_utils.generate_file_id()

        # Convert to SlideOutline objects
        slides = [SlideOutline(**slide) for slide in plan_result["slides"]]

        # Store plan
        plan = {
            "plan_id": plan_id,
            "project_id": project_id,
            "slides": [s.dict() for s in slides],
            "total_slides": plan_result["total_slides"],
            "status": "ready",
            "created_at": datetime.now().isoformat()
        }
        plans_db[plan_id] = plan

        logger.info(f"Plan generated: {plan_id} with {plan_result['total_slides']} slides")

        return PlanResponse(
            plan_id=plan_id,
            slides=slides,
            total_slides=plan_result["total_slides"],
            status="ready",
            created_at=plan["created_at"]
        )

    except Exception as e:
        logger.error(f"Error generating plan: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to generate plan: {str(e)}")


# ============================================================================
# Chat
# ============================================================================

@app.post("/api/projects/{project_id}/chat", response_model=ChatResponse)
async def chat_about_plan(project_id: str, request: ChatRequest):
    """
    Chat with AI to discuss and refine the plan.

    Args:
        project_id: Project ID
        request: Chat request with message

    Returns:
        AI response and potentially updated plan
    """
    # Validate project exists
    if project_id not in projects_db:
        raise HTTPException(status_code=404, detail="Project not found")

    # Get or create conversation
    conversation_id = file_utils.generate_file_id()
    if project_id not in conversations_db:
        conversations_db[project_id] = []

    try:
        # Get current plan if provided
        current_plan = None
        if request.plan_id:
            if request.plan_id not in plans_db:
                raise HTTPException(status_code=404, detail="Plan not found")
            current_plan = plans_db[request.plan_id]
        else:
            # Get most recent plan for project
            project_plans = [p for p in plans_db.values() if p["project_id"] == project_id]
            if project_plans:
                current_plan = sorted(project_plans, key=lambda x: x["created_at"])[-1]

        if not current_plan:
            raise HTTPException(status_code=400, detail="No plan found for this project")

        # Convert conversation history to dict format
        history = [{"role": msg.role, "content": msg.content} for msg in request.conversation_history]

        # Chat with AI
        ai_agent = AIAgent()
        chat_result = ai_agent.chat_about_plan(
            message=request.message,
            current_plan=current_plan,
            conversation_history=history
        )

        # Store message in conversation
        conversations_db[project_id].append({
            "role": "user",
            "content": request.message,
            "timestamp": datetime.now().isoformat()
        })
        conversations_db[project_id].append({
            "role": "assistant",
            "content": chat_result["response"],
            "timestamp": datetime.now().isoformat()
        })

        # Update plan if changed
        updated_plan_response = None
        if chat_result["plan_changed"] and chat_result["updated_plan"]:
            # Store updated plan
            new_plan_id = file_utils.generate_file_id()
            updated_plan = chat_result["updated_plan"]

            plan = {
                "plan_id": new_plan_id,
                "project_id": project_id,
                "slides": updated_plan["slides"],
                "total_slides": updated_plan["total_slides"],
                "status": "ready",
                "created_at": datetime.now().isoformat()
            }
            plans_db[new_plan_id] = plan

            updated_plan_response = PlanResponse(
                plan_id=new_plan_id,
                slides=[SlideOutline(**s) for s in updated_plan["slides"]],
                total_slides=updated_plan["total_slides"],
                status="ready",
                created_at=plan["created_at"]
            )

        logger.info(f"Chat response generated, plan_changed: {chat_result['plan_changed']}")

        return ChatResponse(
            response=chat_result["response"],
            updated_plan=updated_plan_response,
            plan_changed=chat_result["plan_changed"],
            conversation_id=conversation_id
        )

    except Exception as e:
        logger.error(f"Error in chat: {e}")
        raise HTTPException(status_code=500, detail=f"Chat failed: {str(e)}")


# ============================================================================
# Generation
# ============================================================================

async def generate_presentation_task(generation_id: str, plan_id: str, style_prefs: Dict):
    """Background task to generate presentation."""
    try:
        generations_db[generation_id]["status"] = GenerationStatus.GENERATING
        generations_db[generation_id]["progress"] = 0

        # Get plan
        plan = plans_db[plan_id]
        slides_data = plan["slides"]

        # Get project and document for source content
        project_id = plan["project_id"]
        project = projects_db[project_id]
        doc_id = project["document_ids"][0]
        source_content = documents_db[doc_id].get("parsed_content", "")

        # Generate detailed content for each slide
        ai_agent = AIAgent()
        detailed_slides = []

        total_slides = len(slides_data)
        for i, slide_outline in enumerate(slides_data):
            # Update progress
            progress = int((i / total_slides) * 80)  # Reserve 20% for final generation
            generations_db[generation_id]["progress"] = progress

            # Generate content for this slide
            slide_content = ai_agent.generate_slide_content(slide_outline, source_content)
            detailed_slides.append({
                "slide_number": slide_outline["slide_number"],
                "title": slide_content["title"],
                "bullets": slide_content["bullets"],
                "layout_type": slide_outline["layout_type"],
                "notes": slide_content["notes"]
            })

            # Small delay to avoid rate limits
            await asyncio.sleep(0.5)

        # Generate PowerPoint
        generations_db[generation_id]["progress"] = 80
        slide_gen = SlideGenerator(template_name=style_prefs.get("template", "clean_modern"))
        slide_gen.generate_from_plan(detailed_slides)

        # Save presentation
        output_path = file_utils.get_output_path(generation_id)
        slide_gen.save(output_path)

        # Update generation record
        generations_db[generation_id]["status"] = GenerationStatus.COMPLETE
        generations_db[generation_id]["progress"] = 100
        generations_db[generation_id]["pptx_file_id"] = generation_id
        generations_db[generation_id]["output_path"] = str(output_path)

        logger.info(f"Presentation generated successfully: {generation_id}")

    except Exception as e:
        logger.error(f"Error generating presentation: {e}")
        generations_db[generation_id]["status"] = GenerationStatus.FAILED
        generations_db[generation_id]["error_message"] = str(e)


@app.post("/api/projects/{project_id}/generate-slides", response_model=GenerationResponse)
async def generate_slides(project_id: str, request: GenerateRequest, background_tasks: BackgroundTasks):
    """
    Generate PowerPoint slides from plan.

    This is an async operation - use the generation_id to check status.

    Args:
        project_id: Project ID
        request: Generation request with plan_id

    Returns:
        Generation ID and status
    """
    # Validate project and plan
    if project_id not in projects_db:
        raise HTTPException(status_code=404, detail="Project not found")

    if request.plan_id not in plans_db:
        raise HTTPException(status_code=404, detail="Plan not found")

    # Generate generation ID
    generation_id = file_utils.generate_file_id()

    # Create generation record
    generations_db[generation_id] = {
        "generation_id": generation_id,
        "project_id": project_id,
        "plan_id": request.plan_id,
        "status": GenerationStatus.GENERATING,
        "progress": 0,
        "started_at": datetime.now().isoformat(),
        "pptx_file_id": None,
        "error_message": None
    }

    # Start background task
    style_prefs = request.style_preferences.dict() if request.style_preferences else {}
    background_tasks.add_task(generate_presentation_task, generation_id, request.plan_id, style_prefs)

    logger.info(f"Started generation: {generation_id}")

    return GenerationResponse(
        generation_id=generation_id,
        status=GenerationStatus.GENERATING,
        estimated_completion_seconds=60
    )


@app.get("/api/generations/{generation_id}/status", response_model=GenerationStatusResponse)
async def get_generation_status(generation_id: str):
    """
    Check status of presentation generation.

    Args:
        generation_id: Generation ID

    Returns:
        Current status and progress
    """
    if generation_id not in generations_db:
        raise HTTPException(status_code=404, detail="Generation not found")

    gen = generations_db[generation_id]

    return GenerationStatusResponse(
        generation_id=generation_id,
        status=gen["status"],
        progress=gen["progress"],
        pptx_file_id=gen.get("pptx_file_id"),
        error_message=gen.get("error_message")
    )


# ============================================================================
# File Download
# ============================================================================

@app.get("/api/files/{file_id}/download")
async def download_file(file_id: str):
    """
    Download generated PowerPoint file.

    Args:
        file_id: File ID (same as generation_id)

    Returns:
        PowerPoint file
    """
    # Check if generation exists
    if file_id not in generations_db:
        raise HTTPException(status_code=404, detail="File not found")

    gen = generations_db[file_id]

    if gen["status"] != GenerationStatus.COMPLETE:
        raise HTTPException(status_code=400, detail="Generation not complete yet")

    output_path = Path(gen["output_path"])

    if not output_path.exists():
        raise HTTPException(status_code=404, detail="Generated file not found")

    # Return file with explicit headers
    from fastapi.responses import FileResponse as FR
    response = FileResponse(
        path=str(output_path),
        media_type="application/vnd.openxmlformats-officedocument.presentationml.presentation",
        filename=f"presentation_{file_id}.pptx"
    )
    # Explicitly set Content-Disposition header to force download with .pptx extension
    response.headers["Content-Disposition"] = f'attachment; filename="presentation_{file_id}.pptx"'
    return response


# ============================================================================
# Startup/Shutdown Events
# ============================================================================

@app.on_event("startup")
async def startup_event():
    """Run on application startup."""
    logger.info("Starting AI PowerPoint Generator API")
    logger.info(f"Upload directory: {settings.UPLOAD_DIR}")
    logger.info(f"Output directory: {settings.OUTPUT_DIR}")


@app.on_event("shutdown")
async def shutdown_event():
    """Run on application shutdown."""
    logger.info("Shutting down AI PowerPoint Generator API")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=settings.BACKEND_PORT)
