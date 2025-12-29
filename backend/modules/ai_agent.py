"""
AI Agent module - Interact with OpenAI GPT-4.

Learning Note - AI Workflow:
----------------------------
1. Analysis: Understand document content
2. Planning: Create slide-by-slide outline
3. Chat: Discuss and refine plan
4. Generation: Create detailed slide content

Each step uses GPT-4 with carefully crafted prompts.
"""

from openai import OpenAI
from config import settings
from typing import Dict, List, Optional
import json
import logging

logger = logging.getLogger(__name__)

client = OpenAI(api_key=settings.OPENAI_API_KEY)


class AIAgent:
    """Handle all AI interactions for presentation generation."""

    @staticmethod
    def analyze_document(document_text: str, document_structure: Dict) -> Dict:
        """
        Analyze document content and provide summary.

        Uses GPT-4 to understand:
        - Main topics
        - Key themes
        - Suggested slide count
        - Document structure

        Args:
            document_text: Full text content of document
            document_structure: Document structure metadata

        Returns:
            Dict with summary, key_topics, suggested_slide_count, document_structure
        """
        # Truncate text to avoid token limits (keep first 5000 words)
        words = document_text.split()
        truncated_text = " ".join(words[:5000])

        prompt = f"""You are a presentation designer analyzing a document.

Document Content:
{truncated_text}

Document Structure:
- Headings: {', '.join(document_structure.get('headings', [])[:10])}
- Has tables: {document_structure.get('has_tables')}
- Word count: ~{len(document_text.split())}

Provide analysis in JSON format:
{{
    "summary": "Brief 3-5 sentence summary",
    "key_topics": ["Topic 1", "Topic 2", "Topic 3", "Topic 4"],
    "suggested_slide_count": <number>,
    "document_structure": {{
        "sections": ["Section 1", "Section 2", ...],
        "has_images": false,
        "has_tables": true,
        "headings": ["Heading 1", ...]
    }}
}}

Focus on:
1. What is the main purpose of this document?
2. What are the 3-5 most important topics?
3. How many slides would cover this well? (usually 1-2 slides per major topic)

Return ONLY valid JSON, no additional text."""

        try:
            response = client.chat.completions.create(
                model=settings.OPENAI_MODEL,
                messages=[
                    {"role": "system", "content": "You are a professional presentation analyst."},
                    {"role": "user", "content": prompt}
                ],
                temperature=settings.TEMPERATURE_ANALYSIS,
                max_tokens=settings.MAX_ANALYSIS_TOKENS
            )

            content = response.choices[0].message.content.strip()

            # Parse JSON response
            # Handle markdown code blocks if present
            if "```json" in content:
                content = content.split("```json")[1].split("```")[0].strip()
            elif "```" in content:
                content = content.split("```")[1].split("```")[0].strip()

            result = json.loads(content)
            logger.info(f"Document analysis completed: {result.get('suggested_slide_count')} slides suggested")
            return result
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse AI response as JSON: {e}")
            logger.error(f"Response content: {content}")
            raise ValueError("AI returned invalid JSON response")
        except Exception as e:
            logger.error(f"Error in document analysis: {e}")
            raise

    @staticmethod
    def generate_plan(
        document_analysis: Dict,
        user_requirements: Optional[str] = None,
        target_audience: str = "general",
        slide_count_preference: Optional[int] = None
    ) -> Dict:
        """
        Generate slide-by-slide presentation plan.

        Creates detailed outline with:
        - Slide titles
        - Content outlines
        - Layout suggestions
        - Presenter notes

        Args:
            document_analysis: Results from analyze_document()
            user_requirements: Additional user instructions
            target_audience: Target audience type
            slide_count_preference: Desired number of slides

        Returns:
            Dict with slides list and total_slides
        """
        summary = document_analysis.get("summary", "")
        topics = document_analysis.get("key_topics", [])
        suggested_count = slide_count_preference or document_analysis.get("suggested_slide_count", 10)

        prompt = f"""Create a PowerPoint presentation plan.

Document Summary:
{summary}

Key Topics:
{', '.join(topics)}

Requirements:
- Target audience: {target_audience}
- Desired slide count: {suggested_count}
- User requirements: {user_requirements or 'None'}

Create a slide-by-slide plan in JSON format:
{{
    "slides": [
        {{
            "slide_number": 1,
            "title": "Compelling Title",
            "content_outline": ["Key point 1", "Key point 2", "Key point 3"],
            "layout_type": "title_slide",
            "notes": "Presenter notes explaining what to say"
        }},
        ...
    ],
    "total_slides": {suggested_count}
}}

Guidelines:
1. Start with title slide
2. Follow with introduction/overview
3. Main content slides (most of presentation)
4. End with conclusion/summary
5. Each slide should have 3-5 bullet points max
6. Bullet points should be concise (10 words or less)
7. Notes should be detailed (2-3 sentences)

Layout types:
- "title_slide": For title/cover slide
- "title_and_content": Standard slide with title and bullets
- "two_content": Two columns of content
- "title_only": Title only, for transition slides

Return ONLY valid JSON."""

        try:
            response = client.chat.completions.create(
                model=settings.OPENAI_MODEL,
                messages=[
                    {"role": "system", "content": "You are an expert presentation designer."},
                    {"role": "user", "content": prompt}
                ],
                temperature=settings.TEMPERATURE_PLANNING,
                max_tokens=settings.MAX_PLAN_TOKENS
            )

            content = response.choices[0].message.content.strip()

            # Parse JSON
            if "```json" in content:
                content = content.split("```json")[1].split("```")[0].strip()
            elif "```" in content:
                content = content.split("```")[1].split("```")[0].strip()

            result = json.loads(content)
            logger.info(f"Plan generated: {result.get('total_slides')} slides")
            return result
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse plan JSON: {e}")
            logger.error(f"Response content: {content}")
            raise ValueError("AI returned invalid plan JSON")
        except Exception as e:
            logger.error(f"Error generating plan: {e}")
            raise

    @staticmethod
    def chat_about_plan(
        message: str,
        current_plan: Dict,
        conversation_history: List[Dict]
    ) -> Dict:
        """
        Interactive chat to discuss and modify plan.

        Allows user to:
        - Ask questions about the plan
        - Request changes to specific slides
        - Add or remove slides
        - Adjust content

        Args:
            message: User's message
            current_plan: Current plan data
            conversation_history: Previous messages

        Returns:
            Dict with response, updated_plan (if changed), and plan_changed flag
        """
        # Build conversation context (limit to last 2000 chars to avoid token limits)
        plan_str = json.dumps(current_plan, indent=2)
        if len(plan_str) > 2000:
            plan_str = plan_str[:2000] + "..."

        system_prompt = f"""You are a presentation designer helping refine a PowerPoint structure.

Current Plan Summary:
- Total slides: {current_plan.get('total_slides', 0)}
- Slide titles: {', '.join([s.get('title', '') for s in current_plan.get('slides', [])[:10]])}

Full Plan (JSON):
{plan_str}

Guidelines:
1. Answer user questions about the plan
2. If user requests changes, provide updated plan in JSON format
3. Be conversational and helpful
4. Explain your reasoning for changes

When updating the plan:
- Maintain the same JSON structure
- Preserve slide numbers (resequence if adding/removing)
- Keep layout types consistent

If you modify the plan, wrap the response in JSON:
{{"plan_changed": true, "response": "Your explanation", "updated_plan": {{...}}}}

If just answering questions:
{{"plan_changed": false, "response": "Your answer"}}"""

        # Build message history (limit to last 10 messages)
        messages = [{"role": "system", "content": system_prompt}]
        messages.extend(conversation_history[-10:])
        messages.append({"role": "user", "content": message})

        try:
            response = client.chat.completions.create(
                model=settings.OPENAI_MODEL_FAST,  # Use faster model for chat
                messages=messages,
                temperature=0.7,
                max_tokens=2000
            )

            content = response.choices[0].message.content.strip()

            # Try to parse as JSON (if plan was updated)
            try:
                if "```json" in content:
                    json_part = content.split("```json")[1].split("```")[0].strip()
                    result = json.loads(json_part)
                elif content.startswith("{"):
                    result = json.loads(content)
                else:
                    # Plain text response
                    result = {
                        "response": content,
                        "updated_plan": None,
                        "plan_changed": False
                    }

                logger.info(f"Chat response generated, plan_changed: {result.get('plan_changed', False)}")
                return result
            except json.JSONDecodeError:
                # If not JSON, just return as conversational response
                return {
                    "response": content,
                    "updated_plan": None,
                    "plan_changed": False
                }
        except Exception as e:
            logger.error(f"Error in chat: {e}")
            raise

    @staticmethod
    def generate_slide_content(
        slide_outline: Dict,
        source_content: str
    ) -> Dict:
        """
        Generate detailed content for a single slide.

        Takes outline and creates:
        - Final title
        - Detailed bullet points
        - Comprehensive presenter notes

        Args:
            slide_outline: Outline for this slide
            source_content: Relevant source material

        Returns:
            Dict with title, bullets, notes
        """
        # Truncate source content to 1000 words
        words = source_content.split()
        truncated_content = " ".join(words[:1000])

        prompt = f"""Generate detailed content for this PowerPoint slide.

Slide Outline:
- Number: {slide_outline['slide_number']}
- Title: {slide_outline['title']}
- Outline: {', '.join(slide_outline.get('content_outline', []))}
- Layout: {slide_outline.get('layout_type', 'title_and_content')}

Relevant Source Material:
{truncated_content}

Generate in JSON format:
{{
    "title": "Final polished title (max 8 words)",
    "bullets": ["Bullet 1", "Bullet 2", "Bullet 3"],
    "notes": "Detailed presenter notes (2-3 paragraphs explaining the slide content and what to say)"
}}

Guidelines:
- Title should be engaging and clear
- 3-5 bullet points max
- Each bullet: 6-10 words
- Notes: Detailed, conversational, 2-3 paragraphs
- Focus on clarity and impact

Return ONLY valid JSON."""

        try:
            response = client.chat.completions.create(
                model=settings.OPENAI_MODEL,
                messages=[
                    {"role": "system", "content": "You are a presentation content writer."},
                    {"role": "user", "content": prompt}
                ],
                temperature=settings.TEMPERATURE_CONTENT,
                max_tokens=settings.MAX_CONTENT_TOKENS
            )

            content = response.choices[0].message.content.strip()

            # Parse JSON
            if "```json" in content:
                content = content.split("```json")[1].split("```")[0].strip()
            elif "```" in content:
                content = content.split("```")[1].split("```")[0].strip()

            result = json.loads(content)
            logger.info(f"Slide content generated for slide {slide_outline['slide_number']}")
            return result
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse slide content JSON: {e}")
            logger.error(f"Response content: {content}")
            raise ValueError("AI returned invalid slide content JSON")
        except Exception as e:
            logger.error(f"Error generating slide content: {e}")
            raise
