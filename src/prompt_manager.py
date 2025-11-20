"""
LLM Prompt Management System

A simple system for managing and formatting prompts for LLM API calls.
"""
from typing import Any
from jinja2 import Template, StrictUndefined


class PromptManager:
    """Manages a collection of prompt templates."""

    def __init__(self):
        self.templates: dict[str, Template] = {}

    def add_template(self, name: str, template_str: str) -> None:
        """Add a new template to the manager."""
        self.templates[name] = Template(template_str, undefined=StrictUndefined)

    def get_prompt(self, template_name: str, variables: dict[str, Any]) -> str:
        """Get a formatted prompt by template name."""
        if template_name not in self.templates:
            raise ValueError(f"Template '{template_name}' not found")
        
        template = self.templates[template_name]
        return template.render(**variables)
