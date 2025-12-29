/**
 * Main App Component
 *
 * Complete workflow for AI PowerPoint generation:
 * 1. Upload documents
 * 2. Analyze content
 * 3. Generate plan
 * 4. Chat with AI
 * 5. Generate slides
 * 6. Download presentation
 */

import { useState, useRef } from 'react';
import * as api from './services/api';
import type {
  DocumentUploadResponse,
  AnalysisResponse,
  PlanResponse,
  ChatMessage,
  GenerationStatusResponse,
} from './types/api';

type WorkflowStep = 'upload' | 'analysis' | 'planning' | 'discussion' | 'generation' | 'complete';

function App() {
  // State management
  const [currentStep, setCurrentStep] = useState<WorkflowStep>('upload');
  const [uploading, setUploading] = useState(false);
  const [analyzing, setAnalyzing] = useState(false);
  const [planning, setPlanning] = useState(false);
  const [generating, setGenerating] = useState(false);
  const [error, setError] = useState<string | null>(null);

  // Data state
  const [uploadedDoc, setUploadedDoc] = useState<DocumentUploadResponse | null>(null);
  const [analysis, setAnalysis] = useState<AnalysisResponse | null>(null);
  const [plan, setPlan] = useState<PlanResponse | null>(null);
  const [chatHistory, setChatHistory] = useState<ChatMessage[]>([]);
  const [chatInput, setChatInput] = useState('');
  const [generationStatus, setGenerationStatus] = useState<GenerationStatusResponse | null>(null);

  const fileInputRef = useRef<HTMLInputElement>(null);
  const chatEndRef = useRef<HTMLDivElement>(null);

  // ============================================================================
  // Step 1: Upload Document
  // ============================================================================

  const handleFileSelect = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;

    setError(null);
    setUploading(true);

    try {
      const result = await api.uploadDocument(file);
      setUploadedDoc(result);
      setCurrentStep('analysis');

      // Auto-start analysis
      handleAnalyze(result.document_id);
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to upload document');
      setUploading(false);
    }
  };

  // ============================================================================
  // Step 2: Analyze Document
  // ============================================================================

  const handleAnalyze = async (documentId: string) => {
    setAnalyzing(true);
    setError(null);

    try {
      const result = await api.analyzeDocument(documentId);
      setAnalysis(result);
      setCurrentStep('planning');
      setAnalyzing(false);
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to analyze document');
      setAnalyzing(false);
    }
  };

  // ============================================================================
  // Step 3: Generate Plan
  // ============================================================================

  const handleGeneratePlan = async () => {
    if (!uploadedDoc || !analysis) return;

    setPlanning(true);
    setError(null);

    try {
      const result = await api.generatePlan(uploadedDoc.project_id, {
        document_ids: [uploadedDoc.document_id],
        target_audience: 'general',
      });
      setPlan(result);
      setCurrentStep('discussion');
      setPlanning(false);
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to generate plan');
      setPlanning(false);
    }
  };

  // ============================================================================
  // Step 4: Chat with AI
  // ============================================================================

  const handleSendMessage = async () => {
    if (!chatInput.trim() || !uploadedDoc || !plan) return;

    const userMessage: ChatMessage = {
      role: 'user',
      content: chatInput,
      timestamp: new Date().toISOString(),
    };

    setChatHistory([...chatHistory, userMessage]);
    setChatInput('');
    setError(null);

    try {
      const result = await api.sendChatMessage(uploadedDoc.project_id, {
        message: userMessage.content,
        plan_id: plan.plan_id,
        conversation_history: chatHistory,
      });

      const assistantMessage: ChatMessage = {
        role: 'assistant',
        content: result.response,
        timestamp: new Date().toISOString(),
      };

      setChatHistory([...chatHistory, userMessage, assistantMessage]);

      // Update plan if changed
      if (result.plan_changed && result.updated_plan) {
        setPlan(result.updated_plan);
      }

      // Auto-scroll to bottom
      setTimeout(() => chatEndRef.current?.scrollIntoView({ behavior: 'smooth' }), 100);
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Chat failed');
    }
  };

  // ============================================================================
  // Step 5: Generate Slides
  // ============================================================================

  const handleGenerateSlides = async () => {
    if (!uploadedDoc || !plan) return;

    setGenerating(true);
    setError(null);
    setCurrentStep('generation');

    try {
      const result = await api.generateSlides(uploadedDoc.project_id, {
        plan_id: plan.plan_id,
      });

      // Poll for status
      const pollInterval = setInterval(async () => {
        try {
          const status = await api.checkGenerationStatus(result.generation_id);
          setGenerationStatus(status);

          if (status.status === 'complete') {
            clearInterval(pollInterval);
            setGenerating(false);
            setCurrentStep('complete');
          } else if (status.status === 'failed') {
            clearInterval(pollInterval);
            setGenerating(false);
            setError(status.error_message || 'Generation failed');
          }
        } catch (err: any) {
          clearInterval(pollInterval);
          setGenerating(false);
          setError('Failed to check generation status');
        }
      }, 2000); // Poll every 2 seconds
    } catch (err: any) {
      setError(err.response?.data?.detail || 'Failed to start generation');
      setGenerating(false);
    }
  };

  // ============================================================================
  // Step 6: Download
  // ============================================================================

  const handleDownload = () => {
    if (generationStatus?.pptx_file_id) {
      api.downloadFile(generationStatus.pptx_file_id);
    }
  };

  // ============================================================================
  // Render
  // ============================================================================

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <header className="bg-white shadow">
        <div className="max-w-7xl mx-auto px-4 py-6">
          <h1 className="text-3xl font-bold text-gray-900">AI PowerPoint Generator</h1>
          <p className="text-gray-600 mt-2">Upload documents, discuss with AI, generate presentations</p>
        </div>
      </header>

      {/* Progress Steps */}
      <div className="max-w-7xl mx-auto px-4 py-6">
        <div className="flex items-center justify-between">
          {['Upload', 'Analysis', 'Planning', 'Discussion', 'Generation', 'Download'].map((step, idx) => {
            const steps: WorkflowStep[] = ['upload', 'analysis', 'planning', 'discussion', 'generation', 'complete'];
            const currentIdx = steps.indexOf(currentStep);
            const isActive = idx <= currentIdx;

            return (
              <div
                key={step}
                className={`flex-1 text-center ${
                  isActive ? 'text-blue-600 font-semibold' : 'text-gray-400'
                }`}
              >
                <div className="text-sm">{step}</div>
              </div>
            );
          })}
        </div>
      </div>

      {/* Error Display */}
      {error && (
        <div className="max-w-7xl mx-auto px-4 py-4">
          <div className="bg-red-100 border border-red-400 text-red-700 px-4 py-3 rounded">
            <strong>Error:</strong> {error}
          </div>
        </div>
      )}

      {/* Main Content */}
      <main className="max-w-7xl mx-auto px-4 py-8">
        {/* Upload Step */}
        {currentStep === 'upload' && (
          <div className="bg-white rounded-lg shadow p-8 text-center">
            <h2 className="text-2xl font-bold mb-4">Upload Document</h2>
            <p className="text-gray-600 mb-8">Upload a Word (.docx) or PowerPoint (.pptx) file to get started</p>
            <input
              type="file"
              ref={fileInputRef}
              onChange={handleFileSelect}
              accept=".docx,.pptx"
              className="hidden"
            />
            <button
              onClick={() => fileInputRef.current?.click()}
              disabled={uploading}
              className="bg-blue-600 text-white px-6 py-3 rounded-lg hover:bg-blue-700 disabled:opacity-50"
            >
              {uploading ? 'Uploading...' : 'Select File'}
            </button>
          </div>
        )}

        {/* Analysis Step */}
        {currentStep === 'analysis' && analyzing && (
          <div className="bg-white rounded-lg shadow p-8 text-center">
            <h2 className="text-2xl font-bold mb-4">Analyzing Document...</h2>
            <p className="text-gray-600">AI is analyzing your document content</p>
            <div className="mt-4 inline-block h-8 w-8 animate-spin rounded-full border-4 border-solid border-blue-600 border-r-transparent"></div>
          </div>
        )}

        {currentStep === 'analysis' && !analyzing && analysis && (
          <div className="bg-white rounded-lg shadow p-8">
            <h2 className="text-2xl font-bold mb-4">Document Analysis</h2>
            <div className="space-y-4">
              <div>
                <h3 className="font-semibold">Summary:</h3>
                <p className="text-gray-700">{analysis.analysis.summary}</p>
              </div>
              <div>
                <h3 className="font-semibold">Key Topics:</h3>
                <ul className="list-disc list-inside text-gray-700">
                  {analysis.analysis.key_topics.map((topic, idx) => (
                    <li key={idx}>{topic}</li>
                  ))}
                </ul>
              </div>
              <div>
                <h3 className="font-semibold">Suggested Slide Count:</h3>
                <p className="text-gray-700">{analysis.analysis.suggested_slide_count} slides</p>
              </div>
            </div>
            <button
              onClick={() => setCurrentStep('planning')}
              className="mt-6 bg-blue-600 text-white px-6 py-3 rounded-lg hover:bg-blue-700"
            >
              Continue to Planning
            </button>
          </div>
        )}

        {/* Planning Step */}
        {currentStep === 'planning' && !plan && (
          <div className="bg-white rounded-lg shadow p-8 text-center">
            <h2 className="text-2xl font-bold mb-4">Generate Presentation Plan</h2>
            <p className="text-gray-600 mb-8">AI will create a detailed slide-by-slide outline</p>
            <button
              onClick={handleGeneratePlan}
              disabled={planning}
              className="bg-blue-600 text-white px-6 py-3 rounded-lg hover:bg-blue-700 disabled:opacity-50"
            >
              {planning ? 'Generating Plan...' : 'Generate Plan'}
            </button>
          </div>
        )}

        {/* Discussion Step */}
        {currentStep === 'discussion' && plan && (
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            {/* Plan View */}
            <div className="bg-white rounded-lg shadow p-6">
              <h2 className="text-2xl font-bold mb-4">Presentation Plan</h2>
              <p className="text-gray-600 mb-4">Total Slides: {plan.total_slides}</p>
              <div className="space-y-4 max-h-96 overflow-y-auto">
                {plan.slides.map((slide) => (
                  <div key={slide.slide_number} className="border-l-4 border-blue-600 pl-4 py-2">
                    <h3 className="font-semibold">
                      Slide {slide.slide_number}: {slide.title}
                    </h3>
                    <ul className="list-disc list-inside text-sm text-gray-600">
                      {slide.content_outline.map((point, idx) => (
                        <li key={idx}>{point}</li>
                      ))}
                    </ul>
                  </div>
                ))}
              </div>
              <button
                onClick={handleGenerateSlides}
                className="mt-6 w-full bg-green-600 text-white px-6 py-3 rounded-lg hover:bg-green-700"
              >
                Approve & Generate Slides
              </button>
            </div>

            {/* Chat Interface */}
            <div className="bg-white rounded-lg shadow p-6 flex flex-col">
              <h2 className="text-2xl font-bold mb-4">Discuss with AI</h2>
              <div className="flex-1 overflow-y-auto mb-4 space-y-4 max-h-96">
                {chatHistory.map((msg, idx) => (
                  <div
                    key={idx}
                    className={`p-3 rounded-lg ${
                      msg.role === 'user' ? 'bg-blue-100 ml-8' : 'bg-gray-100 mr-8'
                    }`}
                  >
                    <div className="font-semibold text-sm mb-1">
                      {msg.role === 'user' ? 'You' : 'AI Assistant'}
                    </div>
                    <div className="text-gray-800">{msg.content}</div>
                  </div>
                ))}
                <div ref={chatEndRef} />
              </div>
              <div className="flex gap-2">
                <input
                  type="text"
                  value={chatInput}
                  onChange={(e) => setChatInput(e.target.value)}
                  onKeyPress={(e) => e.key === 'Enter' && handleSendMessage()}
                  placeholder="Ask about the plan or request changes..."
                  className="flex-1 border rounded-lg px-4 py-2"
                />
                <button
                  onClick={handleSendMessage}
                  disabled={!chatInput.trim()}
                  className="bg-blue-600 text-white px-6 py-2 rounded-lg hover:bg-blue-700 disabled:opacity-50"
                >
                  Send
                </button>
              </div>
            </div>
          </div>
        )}

        {/* Generation Step */}
        {currentStep === 'generation' && generating && (
          <div className="bg-white rounded-lg shadow p-8 text-center">
            <h2 className="text-2xl font-bold mb-4">Generating Presentation...</h2>
            <p className="text-gray-600 mb-4">This will take 30-60 seconds. Please wait.</p>
            {generationStatus && (
              <div className="w-full bg-gray-200 rounded-full h-4 mb-4">
                <div
                  className="bg-blue-600 h-4 rounded-full transition-all"
                  style={{ width: `${generationStatus.progress}%` }}
                ></div>
              </div>
            )}
            <p className="text-sm text-gray-500">
              Progress: {generationStatus?.progress || 0}%
            </p>
          </div>
        )}

        {/* Complete Step */}
        {currentStep === 'complete' && generationStatus && (
          <div className="bg-white rounded-lg shadow p-8 text-center">
            <h2 className="text-2xl font-bold mb-4 text-green-600">
              Presentation Generated Successfully!
            </h2>
            <p className="text-gray-600 mb-8">Your presentation is ready to download</p>
            <button
              onClick={handleDownload}
              className="bg-green-600 text-white px-8 py-4 rounded-lg hover:bg-green-700 text-lg"
            >
              Download Presentation
            </button>
            <div className="mt-6">
              <button
                onClick={() => {
                  setCurrentStep('upload');
                  setUploadedDoc(null);
                  setAnalysis(null);
                  setPlan(null);
                  setChatHistory([]);
                  setGenerationStatus(null);
                }}
                className="text-blue-600 hover:underline"
              >
                Create Another Presentation
              </button>
            </div>
          </div>
        )}
      </main>
    </div>
  );
}

export default App;
