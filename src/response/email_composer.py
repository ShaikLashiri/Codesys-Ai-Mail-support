"""
Email response composer for the AI Support Email Analysis System (MVP).

Generates a professional draft response email from extracted requirements
and the generated solution using YAML templates from config/response_templates.yaml.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any, Dict, Optional

import yaml

from src.utils.logger import get_logger

logger = get_logger(__name__)

DEFAULT_TEMPLATES_PATH = "config/response_templates.yaml"

# Built-in fallback template
_FALLBACK_TEMPLATE = """\
Dear {contact_name},

Thank you for reaching out to our support team.

We have received your inquiry regarding {product} and have carefully analysed your requirement:
"{requirement}"

Based on our analysis and product documentation, here is our recommendation:

{solution}

Our team will review the details further and connect with you shortly to discuss next steps.
Please share your availability for a follow-up discussion.

Regards,
Support Team
CODESYS Technical Support
"""


class EmailComposer:
    """Generates professional response email drafts.

    Args:
        templates_path: Path to the response_templates.yaml file.
    """

    def __init__(self, templates_path: str = DEFAULT_TEMPLATES_PATH) -> None:
        self._templates = self._load_templates(templates_path)
        logger.info("EmailComposer initialised")

    def generate(
        self,
        email: Any,
        extracted: Dict[str, str],
        solution: str,
    ) -> str:
        """Generate a response email draft.

        Args:
            email: Processed Email object (has sender, subject, body).
            extracted: Dict with company_name, contact, requirement, product, priority.
            solution: The generated solution recommendation text.

        Returns:
            A formatted plain-text email draft string.
        """
        contact_name = extracted.get("contact") or "Customer"
        product = extracted.get("product") or "the requested product/solution"
        requirement = extracted.get("requirement", "your inquiry")

        # Try to find a product-specific or general template
        template_text = self._select_template(extracted.get("product", ""))

        try:
            draft = template_text.format(
                contact_name=contact_name,
                product=product,
                requirement=requirement,
                solution=solution,
            )
        except (KeyError, IndexError):
            # Fallback if template has unexpected placeholders
            draft = _FALLBACK_TEMPLATE.format(
                contact_name=contact_name,
                product=product,
                requirement=requirement,
                solution=solution,
            )

        logger.debug("Generated response draft (%d chars)", len(draft))
        return draft

    # ------------------------------------------------------------------
    # Private helpers
    # ------------------------------------------------------------------

    def _select_template(self, product: str) -> str:
        """Select a template based on the product name.

        Checks for product-specific template first, then falls back to general.

        Args:
            product: Product name string (e.g. 'CODESYS HMI').

        Returns:
            Template string.
        """
        if not self._templates:
            return _FALLBACK_TEMPLATE

        # Product-specific lookup (case-insensitive substring match)
        product_lower = product.lower()
        for key, template in self._templates.items():
            if key.lower() in product_lower or product_lower in key.lower():
                body = template.get("body", "")
                if body:
                    return body

        # General template
        general = self._templates.get("general", {})
        body = general.get("body", "")
        return body if body else _FALLBACK_TEMPLATE

    def _load_templates(self, path: str) -> Dict[str, Any]:
        """Load templates from the YAML file.

        Returns:
            Dict of template name → template dict. Empty dict on failure.
        """
        try:
            resolved = Path(path)
            if not resolved.is_absolute():
                project_root = Path(__file__).resolve().parents[2]
                resolved = project_root / path

            if not resolved.exists():
                logger.warning("Templates file not found at %s, using built-in defaults.", resolved)
                return {}

            with open(resolved, "r", encoding="utf-8") as fh:
                data = yaml.safe_load(fh) or {}

            templates = data.get("templates", {})
            logger.info("Loaded %d response template(s) from %s", len(templates), resolved)
            return templates

        except Exception as exc:
            logger.error("Failed to load templates: %s. Using built-in defaults.", exc)
            return {}
