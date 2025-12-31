"""LLM service for natural language processing and analysis."""

from typing import Optional, List, Dict, Any
import anthropic
import json
from tenacity import retry, stop_after_attempt, wait_exponential

from app.core.config import settings


class LLMService:
    """Service for LLM-powered natural language processing."""

    def __init__(self):
        self.client = None
        if settings.ANTHROPIC_API_KEY:
            self.client = anthropic.Anthropic(api_key=settings.ANTHROPIC_API_KEY)

    def _ensure_client(self):
        """Ensure LLM client is available."""
        if not self.client:
            raise ValueError("ANTHROPIC_API_KEY not configured")

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10))
    def interpret_search_query(self, query: str) -> Dict[str, Any]:
        """Interpret natural language search query into structured filters."""
        self._ensure_client()

        prompt = f"""Analyze this government tender search query and extract structured information.

Query: "{query}"

Extract the following if present:
1. Industry/sector keywords
2. Location (state/city)
3. Budget/value constraints
4. Timeline preferences
5. Tender type preferences
6. Specific requirements mentioned

Respond in JSON format:
{{
    "keywords": ["list of industry/sector keywords"],
    "nic_codes": ["suggested NIC codes if identifiable"],
    "location": {{"state": "state name or null", "city": "city name or null"}},
    "value_range": {{"min": number or null, "max": number or null}},
    "timeline": {{"deadline_preference": "urgent/within_week/within_month/any"}},
    "tender_types": ["open/limited/single/two_stage"],
    "requirements": ["specific requirements mentioned"],
    "search_text": "optimized search text for semantic matching"
}}"""

        message = self.client.messages.create(
            model=settings.LLM_MODEL,
            max_tokens=1024,
            messages=[{"role": "user", "content": prompt}],
        )

        response_text = message.content[0].text
        # Extract JSON from response
        try:
            # Try to find JSON in the response
            start = response_text.find("{")
            end = response_text.rfind("}") + 1
            if start >= 0 and end > start:
                return json.loads(response_text[start:end])
        except json.JSONDecodeError:
            pass

        # Fallback: return basic structure
        return {
            "keywords": [query],
            "search_text": query,
            "nic_codes": [],
            "location": {"state": None, "city": None},
            "value_range": {"min": None, "max": None},
            "timeline": {"deadline_preference": "any"},
            "tender_types": [],
            "requirements": [],
        }

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10))
    def analyze_opportunity(
        self,
        tender_data: Dict[str, Any],
        business_profile: Optional[Dict[str, Any]] = None,
        questions: Optional[List[str]] = None,
    ) -> Dict[str, Any]:
        """Analyze a tender opportunity with AI."""
        self._ensure_client()

        tender_context = f"""
Tender Title: {tender_data.get('title', 'N/A')}
Organization: {tender_data.get('organization', 'N/A')}
Department: {tender_data.get('department', 'N/A')}
Description: {tender_data.get('description', 'N/A')}
Category: {tender_data.get('category', 'N/A')}
Estimated Value: {tender_data.get('estimated_value', 'N/A')} INR
Submission Deadline: {tender_data.get('submission_deadline', 'N/A')}
Eligibility Criteria: {tender_data.get('eligibility_criteria', 'N/A')}
EMD Amount: {tender_data.get('emd_amount', 'N/A')} INR
Tender Fee: {tender_data.get('tender_fee', 'N/A')} INR
Location: {tender_data.get('state', 'N/A')}, {tender_data.get('location', 'N/A')}
"""

        profile_context = ""
        if business_profile:
            profile_context = f"""

Business Profile:
Company: {business_profile.get('company_name', 'N/A')}
Description: {business_profile.get('description', 'N/A')}
Primary Industry (NIC): {business_profile.get('primary_nic_code', 'N/A')}
Capabilities: {business_profile.get('capabilities', 'N/A')}
Certifications: {', '.join(business_profile.get('certifications', []) or [])}
Turnover: {business_profile.get('turnover_range', 'N/A')}
Location: {business_profile.get('state', 'N/A')}, {business_profile.get('city', 'N/A')}
"""

        questions_context = ""
        if questions:
            questions_context = f"\n\nSpecific questions to answer:\n" + "\n".join(
                f"- {q}" for q in questions
            )

        prompt = f"""Analyze this Indian government tender opportunity and provide comprehensive insights.

{tender_context}
{profile_context}
{questions_context}

Provide analysis in JSON format:
{{
    "summary": "2-3 sentence executive summary",
    "key_requirements": ["list of key requirements extracted"],
    "eligibility_analysis": "detailed eligibility assessment",
    "estimated_competition": "low/medium/high with reasoning",
    "recommended_actions": ["actionable steps to prepare bid"],
    "risks": ["potential risks and concerns"],
    "match_assessment": "assessment of fit with business profile (if provided)",
    "answers": {{"question": "answer"}} (if questions provided)
}}"""

        message = self.client.messages.create(
            model=settings.LLM_MODEL,
            max_tokens=2048,
            messages=[{"role": "user", "content": prompt}],
        )

        response_text = message.content[0].text
        try:
            start = response_text.find("{")
            end = response_text.rfind("}") + 1
            if start >= 0 and end > start:
                return json.loads(response_text[start:end])
        except json.JSONDecodeError:
            pass

        return {
            "summary": response_text[:500],
            "key_requirements": [],
            "eligibility_analysis": "Analysis not available",
            "recommended_actions": [],
            "risks": [],
        }

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10))
    def suggest_nic_codes(
        self, business_description: str, capabilities: Optional[str] = None
    ) -> List[Dict[str, str]]:
        """Suggest appropriate NIC codes based on business description."""
        self._ensure_client()

        context = f"Business Description: {business_description}"
        if capabilities:
            context += f"\nCapabilities: {capabilities}"

        prompt = f"""Based on this business profile, suggest the most appropriate Indian National Industrial Classification (NIC) codes.

{context}

Suggest up to 5 relevant NIC codes. For each, provide:
1. The NIC code (2-5 digit)
2. The official description
3. Why it's relevant

Respond in JSON format:
{{
    "suggestions": [
        {{
            "code": "NIC code",
            "description": "Official NIC description",
            "relevance": "Why this code is appropriate"
        }}
    ]
}}"""

        message = self.client.messages.create(
            model=settings.LLM_MODEL,
            max_tokens=1024,
            messages=[{"role": "user", "content": prompt}],
        )

        response_text = message.content[0].text
        try:
            start = response_text.find("{")
            end = response_text.rfind("}") + 1
            if start >= 0 and end > start:
                data = json.loads(response_text[start:end])
                return data.get("suggestions", [])
        except json.JSONDecodeError:
            pass

        return []

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10))
    def generate_tender_summary(self, tender_data: Dict[str, Any]) -> str:
        """Generate a concise summary of a tender."""
        self._ensure_client()

        prompt = f"""Create a concise 2-3 sentence summary of this Indian government tender:

Title: {tender_data.get('title', 'N/A')}
Organization: {tender_data.get('organization', 'N/A')}
Description: {tender_data.get('description', 'N/A')}
Category: {tender_data.get('category', 'N/A')}
Value: {tender_data.get('estimated_value', 'N/A')} INR
Deadline: {tender_data.get('submission_deadline', 'N/A')}

Focus on: what's being procured, by whom, key requirements, and deadline."""

        message = self.client.messages.create(
            model=settings.LLM_MODEL,
            max_tokens=256,
            messages=[{"role": "user", "content": prompt}],
        )

        return message.content[0].text.strip()


_llm_service: Optional[LLMService] = None


def get_llm_service() -> LLMService:
    """Get singleton instance of LLM service."""
    global _llm_service
    if _llm_service is None:
        _llm_service = LLMService()
    return _llm_service
