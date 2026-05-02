import json
from datetime import datetime, timezone
from typing import Dict, Any, List, Optional
from google import genai
from app.config import settings


def _get_client():
    """Create a Gemini client instance."""
    return genai.Client(api_key=settings.GEMINI_API_KEY)


def _generate(prompt: str) -> str:
    """Send a prompt to Gemini and return the response text."""
    client = _get_client()
    response = client.models.generate_content(
        model=settings.GEMINI_MODEL,
        contents=prompt,
    )
    return response.text or ""


def analyze_risk_assessment(
    model_name: str,
    intended_purpose: str,
    model_type: str,
    questionnaire_answers: Dict[str, Any],
) -> Dict[str, Any]:
    """Use Gemini to analyze risk assessment questionnaire and classify AI system risk."""

    prompt = f"""You are an EU AI Act compliance expert. Analyze the following AI system and its risk questionnaire responses.

Provide your response in this exact JSON format (no markdown, no code fences, just raw JSON):
{{
    "risk_level": "high",
    "reasoning": "Detailed reasoning citing specific EU AI Act articles...",
    "recommendations": ["Recommendation 1", "Recommendation 2", "Recommendation 3", "Recommendation 4", "Recommendation 5"],
    "fundamental_rights_impact": "Assessment of impact on fundamental rights..."
}}

Risk levels: "unacceptable", "high", "limited", "minimal"

AI System Details:
- Name: {model_name}
- Purpose: {intended_purpose}
- Type: {model_type}
- Questionnaire Responses: {json.dumps(questionnaire_answers, indent=2)}

Important EU AI Act Classification Rules:
- Unacceptable: Social scoring, real-time biometric identification in public, manipulation
- High: Biometric identification, critical infrastructure, education, employment, law enforcement, migration, justice
- Limited: Chatbots, emotion recognition, deepfakes (transparency obligations only)
- Minimal: Spam filters, video games, inventory management"""

    try:
        text = _generate(prompt)
        # Clean any markdown formatting
        text = text.strip()
        if text.startswith("```"):
            text = text.split("\n", 1)[1]
        if text.endswith("```"):
            text = text.rsplit("```", 1)[0]
        text = text.replace("```json", "").replace("```", "").strip()
        return json.loads(text)
    except (json.JSONDecodeError, Exception) as e:
        return {
            "risk_level": "high",
            "reasoning": f"Automated analysis encountered an issue. Manual review recommended. Raw response: {str(e)[:200]}",
            "recommendations": ["Conduct manual risk assessment", "Consult EU AI Act compliance officer"],
            "fundamental_rights_impact": "Unable to assess automatically. Manual review required.",
        }


def generate_compliance_report(
    model_name: str,
    intended_purpose: str,
    model_type: str,
    risk_level: str,
    model_version: str = "1.0",
    prepared_by: str = "",
    organization: str = "",
    bias_summary: str = "No bias assessment performed yet.",
    xai_summary: str = "No explainability analysis performed yet.",
    drift_status: str = "No drift monitoring data available.",
    oversight_summary: str = "No human oversight records yet.",
) -> str:
    """Generate a full EU AI Act Annex IV Technical Documentation report using Gemini."""

    today = datetime.now(timezone.utc).strftime("%B %d, %Y")
    preparer = prepared_by or "ScudoAI Compliance Engine"
    org = organization or "Organization"

    prompt = f"""You are an expert EU AI Act compliance consultant. Generate a comprehensive Technical Documentation report
following EU AI Act Annex IV requirements for the following AI system.

Write the report in professional Markdown format. This is an official compliance document.

IMPORTANT RULES:
- Use TODAY'S DATE: {today}
- Do NOT invent dates from 2023 or any other year. All dates must be {today} or later.
- Use the exact names provided below for the AI system, preparer, and organization.

## Document Metadata (include this at the very top of the report)
- **Document Title**: EU AI Act Technical Documentation — {model_name}
- **Document Version**: {model_version}
- **Date**: {today}
- **AI System Name**: {model_name} v{model_version}
- **Risk Classification**: {risk_level}
- **Prepared for**: {org}
- **Prepared by**: {preparer}
- **Generated via**: ScudoAI Compliance Platform (Gemini AI)

## AI System Details
- **Name**: {model_name}
- **Version**: {model_version}
- **Purpose**: {intended_purpose}
- **Type**: {model_type}
- **Risk Level**: {risk_level}

## Available Assessment Data
- **Bias Assessment**: {bias_summary}
- **Explainability Analysis**: {xai_summary}
- **Drift Monitoring**: {drift_status}
- **Human Oversight Log**: {oversight_summary}

## Required Report Structure (EU AI Act Annex IV)

Generate the following sections with professional detail:

1. **General Description** (Article 11) — System purpose, version, intended use, developer info
2. **Risk Management Assessment** (Article 9) — Identified risks, mitigation measures, residual risks
3. **Data Governance** (Article 10) — Training data description, quality measures, bias mitigation
4. **Transparency and Interpretability** (Article 13) — How outputs can be interpreted, limitations
5. **Human Oversight Provisions** (Article 14) — Oversight mechanisms, intervention capabilities
6. **Accuracy, Robustness and Cybersecurity** (Article 15) — Performance metrics, resilience measures
7. **Compliance Status and Recommendations** — Overall assessment, gaps identified, next steps

Include specific EU AI Act article references throughout. Be thorough and professional.
Do NOT use placeholder brackets like [Client Name] — use the actual values provided above."""

    try:
        return _generate(prompt)
    except Exception as e:
        return f"# Compliance Report Generation Error\n\nUnable to generate report: {str(e)}\n\nPlease retry or contact support."


def interpret_bias_results(
    statistical_parity: float,
    equalized_odds: float,
    disparate_impact: float,
    protected_attributes: List[str],
    details: Dict[str, Any],
) -> str:
    """Use Gemini to interpret bias detection results in plain language."""

    prompt = f"""You are an AI fairness expert. Analyze these bias detection results and provide a clear,
actionable interpretation. Write 3-4 paragraphs.

## Bias Metrics
- Statistical Parity Difference: {statistical_parity:.4f} (ideal: 0, acceptable: -0.1 to 0.1)
- Equalized Odds Difference: {equalized_odds:.4f} (ideal: 0, acceptable: -0.1 to 0.1)
- Disparate Impact Ratio: {disparate_impact:.4f} (ideal: 1.0, legal threshold: 0.8-1.25)

## Protected Attributes Analyzed: {', '.join(protected_attributes)}

## Detailed Breakdown: {json.dumps(details, indent=2)}

Provide:
1. Plain-English summary of findings (is the model fair or biased?)
2. Which protected groups are most affected and how
3. Recommended mitigation strategies
4. EU AI Act compliance implications (Articles 9, 10)"""

    try:
        return _generate(prompt)
    except Exception as e:
        return f"Bias interpretation unavailable: {str(e)}"


def generate_xai_summary(
    model_type: str,
    method: str,
    top_features: Dict[str, float],
    model_name: str,
) -> str:
    """Generate an executive-friendly explainability summary using Gemini."""

    prompt = f"""Create an executive-friendly summary of this ML model's explainability analysis.
Write 3-4 paragraphs in clear, non-technical language.

## Model: {model_name} ({model_type})
## Method Used: {method.upper()}

## Top Feature Importances:
{json.dumps(top_features, indent=2)}

Explain:
1. What factors most influence this model's decisions (in plain English)
2. Are there any concerning patterns in the feature importance
3. How transparent is this model for EU AI Act Article 13 compliance
4. Recommendations for improving interpretability"""

    try:
        return _generate(prompt)
    except Exception as e:
        return f"Explainability summary unavailable: {str(e)}"
