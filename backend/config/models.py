"""
Data models for the PPT Generator API.
Following FastAPI + Pydantic best practices.

=== LEARNING NOTES FOR BEGINNERS ===

What are Pydantic models?
--------------------------
Pydantic is a Python library that helps us define data structures with automatic
validation. Think of it as a way to describe what data should look like.

Why use Pydantic?
-----------------
1. VALIDATION: Automatically checks if data has the right types
   Example: If we say age should be an integer, Pydantic ensures it is

2. SERIALIZATION: Converts Python objects to JSON (for API responses)
   Example: Our Python dict becomes JSON that browsers can understand

3. DOCUMENTATION: FastAPI uses these models to auto-generate API docs
   Example: The /docs page shows what data each endpoint expects/returns

4. TYPE SAFETY: Your IDE can autocomplete and catch errors before running
   Example: If you type "response.user_name" but it's actually "username", IDE warns you

What is BaseModel?
------------------
BaseModel is the parent class from Pydantic. When we write "class MyModel(BaseModel)",
we're saying "MyModel is a type of BaseModel" - it inherits validation powers.

What are Enums?
---------------
Enums (Enumerations) are a way to define a fixed set of allowed values.
Think of it like multiple choice - only certain answers are valid.

Example:
    class Color(str, Enum):
        RED = "red"
        BLUE = "blue"

    # This is valid:
    my_color = Color.RED  # "red"

    # This would cause an error:
    my_color = "green"  # Not in the enum!

Why use type hints like ": str" or ": int"?
--------------------------------------------
Type hints tell Python (and your IDE) what type of data a variable should hold.
They don't enforce types at runtime by themselves, but:
- Pydantic uses them for validation
- Your IDE uses them for autocomplete and error checking
- Other developers can understand your code better
"""

# ============================================================================
# IMPORTS
# ============================================================================

from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from enum import Enum
from datetime import datetime

# BaseModel: The parent class for all our data models
# Field: Allows us to add validation rules and descriptions
# List, Optional, Dict: Type hints for complex data types
#   - List[str] means "a list where each item is a string"
#   - Optional[str] means "either a string or None (no value)"
#   - Dict[str, int] means "a dictionary with string keys and integer values"
# Enum: For creating fixed sets of allowed values
# datetime: For working with dates and times


# ============================================================================
# ENUMS - Fixed Sets of Allowed Values
# ============================================================================

class DocumentType(str, Enum):
    """
    Supported document types for upload.

    LEARNING NOTE:
    This enum defines which file types our API accepts.
    By using an Enum, we ensure only "docx" or "pptx" are valid values.

    The (str, Enum) part means:
    - str: The values are strings
    - Enum: This is an enumeration (fixed set of choices)

    Usage in code:
        if doc_type == DocumentType.DOCX:
            # Process Word document
    """
    DOCX = "docx"  # Microsoft Word documents
    PPTX = "pptx"  # Microsoft PowerPoint presentations


class LayoutType(str, Enum):
    """
    PowerPoint slide layout types.

    LEARNING NOTE:
    PowerPoint has different slide layouts (templates).
    Each layout has different placeholders for content.

    For example:
    - TITLE_SLIDE: Has large title and subtitle areas (for cover slides)
    - TITLE_AND_CONTENT: Has title at top, content area below (most common)
    - TWO_CONTENT: Has title at top, two side-by-side content areas

    When we generate slides, we choose the appropriate layout for each slide.
    """
    TITLE_SLIDE = "title_slide"              # Cover slide with title and subtitle
    TITLE_AND_CONTENT = "title_and_content"  # Title + bullet points (most common)
    TWO_CONTENT = "two_content"              # Two columns of content
    BLANK = "blank"                          # Empty slide (rarely used)
    TITLE_ONLY = "title_only"                # Just a title, no content area


class GenerationStatus(str, Enum):
    """
    Status of document processing workflow.

    LEARNING NOTE:
    This tracks where a document is in our processing pipeline.
    The workflow goes like this:

    1. UPLOADED    - User uploaded the file
    2. ANALYZING   - AI is reading and understanding the document
    3. ANALYZED    - Analysis complete, we have a summary
    4. PLANNING    - AI is creating the slide outline
    5. PLAN_READY  - Slide plan is ready for user review
    6. GENERATING  - Creating the actual PowerPoint file
    7. COMPLETE    - Done! File ready to download
    8. FAILED      - Something went wrong (shown to user)

    Why track status?
    - Lets users know what's happening (progress indicator)
    - Helps us debug issues (where did it fail?)
    - Enables async processing (do work in background)
    """
    UPLOADED = "uploaded"
    ANALYZING = "analyzing"
    ANALYZED = "analyzed"
    PLANNING = "planning"
    PLAN_READY = "plan_ready"
    GENERATING = "generating"
    COMPLETE = "complete"
    FAILED = "failed"


# ============================================================================
# DOCUMENT UPLOAD MODELS
# ============================================================================
# These models define the structure of data when users upload documents

class DocumentUploadResponse(BaseModel):
    """
    Response after document upload.

    LEARNING NOTE:
    This is what the API sends back after a successful file upload.
    The frontend receives this data and can display it to the user.

    Why return all this info?
    - document_id: Unique identifier for tracking this specific document
    - filename: Show user what they uploaded
    - size_mb: Display file size (could warn if too large)
    - type: Know if it's Word or PowerPoint
    - status: Show current processing state
    - project_id: Group multiple documents together if needed
    - upload_time: Record when this happened

    Example JSON response:
    {
        "document_id": "abc-123",
        "filename": "report.docx",
        "size_mb": 2.5,
        "type": "docx",
        "status": "uploaded",
        "project_id": "project-456",
        "upload_time": "2024-12-29T10:30:00"
    }
    """
    document_id: str         # Unique ID for this document (UUID)
    filename: str            # Original filename from user's computer
    size_mb: float          # File size in megabytes (e.g., 2.5 MB)
    type: DocumentType      # Either "docx" or "pptx" (using our Enum)
    status: GenerationStatus # Current processing status
    project_id: str         # Groups related documents together
    upload_time: str        # When uploaded (ISO format timestamp)


# ============================================================================
# DOCUMENT ANALYSIS MODELS
# ============================================================================
# These models define the structure of AI analysis results

class DocumentStructure(BaseModel):
    """
    High-level document structure information.

    LEARNING NOTE:
    This captures the organization of the document.
    It helps the AI understand how the content is arranged.

    Think of it like a table of contents:
    - sections: Major divisions of the document
    - headings: All the heading texts
    - has_images: Whether there are pictures
    - has_tables: Whether there are data tables

    Why is this useful?
    - Helps AI understand document organization
    - Influences how many slides we create
    - Determines if we need special slide layouts (for tables)
    """
    sections: List[str]  # List of main section names (e.g., ["Introduction", "Methods"])
    has_images: bool     # True if document contains images, False otherwise
    has_tables: bool     # True if document contains data tables
    headings: List[str]  # All heading texts found in the document


class DocumentAnalysis(BaseModel):
    """
    AI analysis results of document content.

    LEARNING NOTE:
    This is the result of sending the document to GPT-4 for analysis.
    The AI reads the content and provides this structured summary.

    The analysis helps us:
    1. Show users a quick summary of their document
    2. Determine how many slides are needed
    3. Identify the main topics to cover
    4. Plan the presentation structure

    The Field(...) syntax adds extra information:
    - description: Explains what this field is for (shows in API docs)
    - ...: Three dots mean "required" (must have a value)

    Example:
        summary="This document discusses Q4 product launch..."
        key_topics=["Market Analysis", "Competition", "Strategy"]
        word_count=850
        suggested_slide_count=12
    """
    summary: str = Field(
        ...,
        description="Brief 3-5 sentence summary of document"
    )
    key_topics: List[str] = Field(
        ...,
        description="Main topics covered in document"
    )
    word_count: int = Field(
        ...,
        description="Total word count"
    )
    suggested_slide_count: int = Field(
        ...,
        description="Recommended number of slides"
    )
    document_structure: DocumentStructure  # Nested model (a model within a model)


class AnalysisResponse(BaseModel):
    """
    Response after document analysis.

    LEARNING NOTE:
    This is sent back to the frontend after AI analyzes the document.
    It contains the document ID (so we know which doc), the full analysis,
    and the current status.

    Why separate AnalysisResponse from DocumentAnalysis?
    - DocumentAnalysis: Pure analysis data
    - AnalysisResponse: Wraps analysis with metadata (ID, status)

    This pattern (wrapping data with metadata) is common in APIs.
    """
    document_id: str             # Which document was analyzed
    analysis: DocumentAnalysis   # The full analysis results
    status: GenerationStatus     # Current status (should be "analyzed")


# ============================================================================
# PLANNING MODELS
# ============================================================================
# These models define slide plans and outlines

class SlideOutline(BaseModel):
    """
    Outline for a single slide.

    LEARNING NOTE:
    This describes one slide in the presentation plan.
    It's like a blueprint - it tells us what the slide will contain,
    but doesn't have the final polished content yet.

    Think of it as planning vs. execution:
    - Outline: "Slide 1 will cover market analysis with 3 bullet points"
    - Final slide: "Market Analysis" title with actual detailed bullets

    Fields explained:
    - slide_number: Position in presentation (1, 2, 3...)
    - title: What goes at the top of the slide
    - content_outline: Preview of main points (bullets/content)
    - layout_type: Which PowerPoint layout to use
    - notes: Speaker notes for presenter
    """
    slide_number: int           # Position: 1, 2, 3, etc.
    title: str                  # Slide title (goes at top)
    content_outline: List[str] = Field(
        ...,
        description="Bullet points or content outline"
    )
    layout_type: LayoutType     # Which slide layout (title_slide, title_and_content, etc.)
    notes: Optional[str] = Field(
        None,
        description="Presenter notes"
    )
    # Optional[str] means this field can be a string OR None (missing)
    # The default value is None, so it's optional when creating the object


class PlanRequest(BaseModel):
    """
    Request to generate presentation plan.

    LEARNING NOTE:
    This is the data the frontend sends to ask for a slide plan.
    It's a "request model" - describes what users can specify.

    Why allow these options?
    - document_ids: Support analyzing multiple documents at once
    - user_requirements: Let users give specific instructions
      Example: "Focus on financial data" or "Keep it simple"
    - target_audience: Affects tone and complexity
      Example: "executives" means keep it high-level
    - slide_count_preference: User might want exactly 10 slides

    All fields except document_ids are Optional:
    - Optional means they can be omitted
    - We provide sensible defaults if they're missing
    """
    document_ids: List[str]  # Required: Which documents to use
    user_requirements: Optional[str] = Field(
        None,
        description="Additional user instructions"
    )
    target_audience: Optional[str] = Field(
        "general",
        description="Target audience for presentation"
    )
    slide_count_preference: Optional[int] = Field(
        None,
        description="Preferred number of slides"
    )


class PlanResponse(BaseModel):
    """
    Generated presentation plan.

    LEARNING NOTE:
    This is sent back after AI creates the slide-by-slide plan.
    It contains the complete outline for the entire presentation.

    The frontend displays this so users can:
    1. Review the plan
    2. Discuss changes with AI via chat
    3. Approve and proceed to generation

    Why track plan_id and created_at?
    - plan_id: Unique identifier (in case user creates multiple plans)
    - created_at: Timestamp for tracking and debugging
    """
    plan_id: str                 # Unique identifier for this plan
    slides: List[SlideOutline]  # List of all slide outlines
    total_slides: int           # How many slides total
    status: str                 # Current status (usually "ready")
    created_at: str             # When this plan was created (ISO timestamp)


# ============================================================================
# CHAT MODELS
# ============================================================================
# These models handle the conversation between user and AI

class ChatMessage(BaseModel):
    """
    Single chat message.

    LEARNING NOTE:
    This represents one message in a conversation.
    Like a text message, it has:
    - role: Who sent it ("user" or "assistant")
    - content: What was said
    - timestamp: When it was sent

    Why track all messages?
    - The AI needs conversation history to understand context
    - Shows users the full conversation
    - Helps AI give better responses (knows what was discussed)

    Example conversation:
    [
        {"role": "user", "content": "Add more detail to slide 5"},
        {"role": "assistant", "content": "I'll expand slide 5..."}
    ]
    """
    role: str       # Either "user" (human) or "assistant" (AI)
    content: str    # The actual message text
    timestamp: datetime  # When this message was sent


class ChatRequest(BaseModel):
    """
    Request to chat about the plan.

    LEARNING NOTE:
    This is sent every time the user sends a chat message.
    It includes the new message plus context.

    Why include conversation_history?
    - AI needs to remember what was discussed
    - Without history, AI wouldn't know "slide 5" refers to a specific slide
    - It's like continuing a conversation vs. starting fresh each time

    Why include plan_id?
    - AI needs to know which plan we're discussing
    - Allows AI to make specific changes to that plan
    """
    message: str  # What the user just said
    plan_id: Optional[str] = None  # Which plan we're discussing
    conversation_history: List[ChatMessage] = Field(
        default_factory=list  # Empty list if not provided
    )
    # default_factory=list creates a new empty list for each instance
    # This avoids a common Python mistake (mutable default arguments)


class ChatResponse(BaseModel):
    """
    Response from AI chat.

    LEARNING NOTE:
    This is what the AI sends back after processing a chat message.

    It might just answer a question (plan_changed=False):
        User: "How many slides will there be?"
        AI: "The plan has 12 slides total."

    Or it might update the plan (plan_changed=True):
        User: "Add more detail to slide 5"
        AI: "I've expanded slide 5 with three additional points..."
        + includes the updated plan

    Why separate response and updated_plan?
    - response: The AI's conversational reply (shown in chat)
    - updated_plan: The actual modified plan (updates the plan view)
    - This lets us do both: chat AND modify the plan
    """
    response: str  # AI's conversational reply
    updated_plan: Optional[PlanResponse] = None  # New plan if it changed
    plan_changed: bool  # Did the plan get modified?
    conversation_id: str  # Unique ID for this conversation


# ============================================================================
# GENERATION MODELS
# ============================================================================
# These models handle PowerPoint file generation

class StylePreferences(BaseModel):
    """
    Styling preferences for generated presentation.

    LEARNING NOTE:
    These settings control the look of the PowerPoint.
    They're all optional with sensible defaults.

    Why allow customization?
    - template: Different visual styles
    - color_scheme: Match company branding
    - font_family: Readability preferences

    In a more advanced version, you might also allow:
    - Logo placement
    - Custom colors
    - Background images
    """
    template: str = Field(
        default="clean_modern",
        description="Template name to use"
    )
    color_scheme: str = Field(
        default="blue_professional",
        description="Color scheme"
    )
    font_family: str = Field(
        default="Arial",
        description="Font family for slides"
    )


class GenerateRequest(BaseModel):
    """
    Request to generate PowerPoint slides.

    LEARNING NOTE:
    This is sent when the user approves the plan and clicks
    "Generate Presentation".

    It's simple because most decisions were made during planning:
    - plan_id: Which plan to turn into a presentation
    - style_preferences: How it should look (optional)

    The actual generation happens asynchronously (in the background)
    because it takes 30-60 seconds.
    """
    plan_id: str  # Which plan to generate from
    style_preferences: Optional[StylePreferences] = Field(
        default_factory=StylePreferences
    )
    # default_factory creates a new StylePreferences with defaults if not provided


class GenerationResponse(BaseModel):
    """
    Response after starting generation.

    LEARNING NOTE:
    This is returned immediately after requesting generation.
    It doesn't contain the finished file (that takes time).
    Instead, it gives you a generation_id to check status later.

    This is like ordering food:
    - You place order (send GenerateRequest)
    - Get order number (generation_id)
    - Check status periodically (is it ready yet?)
    - Pick up when complete

    Why async?
    - Generation takes 30-60 seconds
    - Don't want to block the user's browser
    - Let them do other things while waiting
    """
    generation_id: str  # Unique ID to check status
    status: GenerationStatus  # Current status (usually "generating")
    estimated_completion_seconds: int  # Rough estimate of how long


class GenerationStatusResponse(BaseModel):
    """
    Status check response for ongoing generation.

    LEARNING NOTE:
    The frontend polls this endpoint every few seconds:
    "Is it done yet? Is it done yet?"

    The response changes as work progresses:
    - progress: 0 → 25 → 50 → 75 → 100
    - status: "generating" → "complete"
    - pptx_file_id: null → "file-123" (when done)

    If something goes wrong:
    - status: "failed"
    - error_message: "OpenAI API error..." (shown to user)

    This polling pattern is common for long-running operations.
    Alternatives include websockets (real-time) but polling is simpler.
    """
    generation_id: str  # Which generation we're checking
    status: GenerationStatus  # Current status
    progress: int = Field(
        ...,
        description="Progress percentage (0-100)"
    )
    pptx_file_id: Optional[str] = None  # File ID when complete
    error_message: Optional[str] = None  # Error details if failed


# ============================================================================
# SLIDE CONTENT MODELS (Internal use)
# ============================================================================

class SlideContent(BaseModel):
    """
    Detailed content for a single slide (used internally).

    LEARNING NOTE:
    This is different from SlideOutline:
    - SlideOutline: Preview/blueprint (planning phase)
    - SlideContent: Final detailed content (generation phase)

    For example:
    Outline: ["Market analysis", "Key findings", "Recommendations"]
    Content: ["Market grew 28% YoY", "Key finding: Privacy concerns", "Recommendation: Add encryption"]

    The AI generates SlideContent from SlideOutline during generation.
    It's "internal" because the frontend doesn't need to see this structure.
    """
    slide_number: int           # Position in presentation
    title: str                  # Final polished title
    bullets: List[str] = Field(
        default_factory=list,
        description="Bullet points"
    )
    layout_type: LayoutType     # Which slide layout to use
    notes: str = Field(
        default="",
        description="Presenter notes"
    )


# ============================================================================
# ERROR MODELS
# ============================================================================

class ErrorResponse(BaseModel):
    """
    Standard error response.

    LEARNING NOTE:
    When something goes wrong, the API sends this instead of data.
    It tells the user what happened in a structured way.

    HTTP status codes indicate error type:
    - 400: Bad request (user sent invalid data)
    - 404: Not found (requested resource doesn't exist)
    - 500: Server error (something broke on our end)

    This model adds details:
    - error: Short description ("Document not found")
    - detail: More information ("Document abc-123 does not exist")
    - status_code: The HTTP status code

    Example:
    {
        "error": "Invalid file type",
        "detail": "Only .docx and .pptx files are supported",
        "status_code": 400
    }
    """
    error: str  # Short error message
    detail: Optional[str] = None  # Detailed explanation
    status_code: int  # HTTP status code (400, 404, 500, etc.)


# ============================================================================
# HEALTH CHECK
# ============================================================================

class HealthResponse(BaseModel):
    """
    Health check response.

    LEARNING NOTE:
    This is returned by the /api/health endpoint.
    It's a simple way to check if the API is running.

    Uses:
    - Monitoring systems check this regularly
    - Frontend can verify backend is available
    - DevOps can set up alerts if it fails

    Example response:
    {
        "status": "healthy",
        "version": "1.0.0",
        "timestamp": "2024-12-29T10:30:00"
    }
    """
    status: str  # Usually "healthy" or "unhealthy"
    version: str  # API version (semantic versioning: major.minor.patch)
    timestamp: str  # Current server time (ISO 8601 format)


# ============================================================================
# SUMMARY FOR BEGINNERS
# ============================================================================
"""
KEY CONCEPTS YOU'VE LEARNED:

1. PYDANTIC MODELS
   - Define data structure with automatic validation
   - Used for API requests and responses
   - Provides type safety and documentation

2. ENUMS
   - Fixed sets of allowed values
   - Prevents invalid data (only allowed options work)
   - Makes code more maintainable

3. TYPE HINTS
   - str, int, float: Basic types
   - List[str]: List of strings
   - Optional[str]: String or None
   - Help IDEs and catch bugs early

4. FIELD DESCRIPTIONS
   - Field(...) adds extra info
   - Descriptions show in API documentation
   - Validation rules can be added

5. NESTED MODELS
   - Models can contain other models
   - Example: AnalysisResponse contains DocumentAnalysis
   - Allows complex but organized data structures

6. REQUEST VS RESPONSE MODELS
   - Request: Data sent TO the API
   - Response: Data sent FROM the API
   - Clear separation of concerns

7. OPTIONAL VS REQUIRED
   - Required fields must have a value
   - Optional fields can be None
   - Default values make APIs user-friendly

NEXT STEPS:
- Look at app.py to see how these models are used in endpoints
- Check modules/ai_agent.py to see data validation in action
- Examine frontend/src/types/api.ts to see TypeScript equivalents
"""
