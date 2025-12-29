/**
 * TypeScript types for API requests and responses.
 * Mirrors the Pydantic models from backend.
 */

export type DocumentType = 'docx' | 'pptx';
export type LayoutType = 'title_slide' | 'title_and_content' | 'two_content' | 'blank' | 'title_only';
export type GenerationStatus =
  | 'uploaded'
  | 'analyzing'
  | 'analyzed'
  | 'planning'
  | 'plan_ready'
  | 'generating'
  | 'complete'
  | 'failed';

// Document Upload
export interface DocumentUploadResponse {
  document_id: string;
  filename: string;
  size_mb: number;
  type: DocumentType;
  status: GenerationStatus;
  project_id: string;
  upload_time: string;
}

// Document Analysis
export interface DocumentStructure {
  sections: string[];
  has_images: boolean;
  has_tables: boolean;
  headings: string[];
}

export interface DocumentAnalysis {
  summary: string;
  key_topics: string[];
  word_count: number;
  suggested_slide_count: number;
  document_structure: DocumentStructure;
}

export interface AnalysisResponse {
  document_id: string;
  analysis: DocumentAnalysis;
  status: GenerationStatus;
}

// Planning
export interface SlideOutline {
  slide_number: number;
  title: string;
  content_outline: string[];
  layout_type: LayoutType;
  notes?: string;
}

export interface PlanRequest {
  document_ids: string[];
  user_requirements?: string;
  target_audience?: string;
  slide_count_preference?: number;
}

export interface PlanResponse {
  plan_id: string;
  slides: SlideOutline[];
  total_slides: number;
  status: string;
  created_at: string;
}

// Chat
export interface ChatMessage {
  role: 'user' | 'assistant';
  content: string;
  timestamp: string;
}

export interface ChatRequest {
  message: string;
  plan_id?: string;
  conversation_history?: ChatMessage[];
}

export interface ChatResponse {
  response: string;
  updated_plan?: PlanResponse;
  plan_changed: boolean;
  conversation_id: string;
}

// Generation
export interface StylePreferences {
  template?: string;
  color_scheme?: string;
  font_family?: string;
}

export interface GenerateRequest {
  plan_id: string;
  style_preferences?: StylePreferences;
}

export interface GenerationResponse {
  generation_id: string;
  status: GenerationStatus;
  estimated_completion_seconds: number;
}

export interface GenerationStatusResponse {
  generation_id: string;
  status: GenerationStatus;
  progress: number;
  pptx_file_id?: string;
  error_message?: string;
}

// Health
export interface HealthResponse {
  status: string;
  version: string;
  timestamp: string;
}
