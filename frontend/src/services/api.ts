/**
 * API service for backend communication.
 * Uses axios for HTTP requests.
 */

import axios from 'axios';
import type {
  DocumentUploadResponse,
  AnalysisResponse,
  PlanRequest,
  PlanResponse,
  ChatRequest,
  ChatResponse,
  GenerateRequest,
  GenerationResponse,
  GenerationStatusResponse,
} from '../types/api';

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

const apiClient = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// ============================================================================
// Document Operations
// ============================================================================

export const uploadDocument = async (file: File): Promise<DocumentUploadResponse> => {
  const formData = new FormData();
  formData.append('file', file);

  const response = await apiClient.post('/api/documents/upload', formData, {
    headers: {
      'Content-Type': 'multipart/form-data',
    },
  });

  return response.data;
};

export const analyzeDocument = async (documentId: string): Promise<AnalysisResponse> => {
  const response = await apiClient.post(`/api/documents/${documentId}/analyze`);
  return response.data;
};

// ============================================================================
// Planning Operations
// ============================================================================

export const generatePlan = async (
  projectId: string,
  request: PlanRequest
): Promise<PlanResponse> => {
  const response = await apiClient.post(`/api/projects/${projectId}/generate-plan`, request);
  return response.data;
};

// ============================================================================
// Chat Operations
// ============================================================================

export const sendChatMessage = async (
  projectId: string,
  request: ChatRequest
): Promise<ChatResponse> => {
  const response = await apiClient.post(`/api/projects/${projectId}/chat`, request);
  return response.data;
};

// ============================================================================
// Generation Operations
// ============================================================================

export const generateSlides = async (
  projectId: string,
  request: GenerateRequest
): Promise<GenerationResponse> => {
  const response = await apiClient.post(`/api/projects/${projectId}/generate-slides`, request);
  return response.data;
};

export const checkGenerationStatus = async (
  generationId: string
): Promise<GenerationStatusResponse> => {
  const response = await apiClient.get(`/api/generations/${generationId}/status`);
  return response.data;
};

// ============================================================================
// File Operations
// ============================================================================

export const getDownloadUrl = (fileId: string): string => {
  return `${API_BASE_URL}/api/files/${fileId}/download`;
};

export const downloadFile = async (fileId: string): Promise<void> => {
  const url = getDownloadUrl(fileId);

  // Fetch the file as blob
  const response = await fetch(url);
  const blob = await response.blob();

  // Create a temporary anchor element to trigger download
  const link = document.createElement('a');
  const blobUrl = window.URL.createObjectURL(blob);

  link.href = blobUrl;
  link.download = `presentation_${fileId}.pptx`; // Force .pptx extension
  document.body.appendChild(link);
  link.click();

  // Cleanup
  document.body.removeChild(link);
  window.URL.revokeObjectURL(blobUrl);
};

export default apiClient;
