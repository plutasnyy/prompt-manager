"""
LLM Prompt Management System with Response Caching

A simple system for managing and formatting prompts for LLM API calls.
now with caching support to reduce API costs.
"""

import hashlib
from typing import Any
from jinja2 import Template, StrictUndefined


# NEW: Cache implementations
class InMemoryCache:
    """Simple in-memory cache implementation."""

    def __init__(self):
        self.data = {}

    def lookup(self, key: str) -> str | None:
        return self.data.get(key)

    def store(self, key: str, value: str) -> None:
        self.data[key] = value


class RedisCache:
    """Redis-backed cache implementation."""

    def __init__(self, host: str = "localhost", port: int = 6379):
        self.host = host
        self.port = port
        self.cache_dict = {}

    def get_cached(self, cache_key: str) -> str | None:
        return self.cache_dict.get(cache_key)

    def set_cached(self, cache_key: str, result: str) -> None:
        self.cache_dict[cache_key] = result


class PromptManager:
    """Manages a collection of prompt templates with caching."""

    def __init__(
        self, cache_type: str = "memory"
    ):  # MODIFIED: Added cache_type parameter
        self.templates: dict[str, Template] = {}
        self.cache_type = cache_type  # NEW

        # NEW: Initialize cache based on type
        if cache_type == "memory":
            self.cache = InMemoryCache()
        elif cache_type == "redis":
            self.cache = RedisCache()

    def add_template(self, name: str, template_str: str) -> None:
        """Add a new template to the manager."""
        self.templates[name] = Template(template_str, undefined=StrictUndefined)

    # NEW: Cache key generation
    def _generate_cache_key(self, template_name: str, variables: dict[str, Any]) -> str:
        """Generate a cache key from template name and variables."""
        d = {}
        for k, v in variables.items():
            d[k] = str(v)
        s = ""
        for k in sorted(d.keys()):
            s = s + k + "=" + d[k] + ";"
        return hashlib.md5((template_name + s).encode()).hexdigest()

    def get_prompt(self, template_name: str, variables: dict[str, Any]) -> str:
        """Get a formatted prompt by template name, with caching."""  # MODIFIED: Added caching
        if template_name not in self.templates:
            raise ValueError(f"Template '{template_name}' not found")

        cache_key = self._generate_cache_key(template_name, variables)  # NEW

        # NEW: Check cache based on type
        if self.cache_type == "memory":
            cached_value = self.cache.lookup(cache_key)
        elif self.cache_type == "redis":
            cached_value = self.cache.get_cached(cache_key)

        # NEW: Return cached if available
        if cached_value is not None:
            return cached_value

        template = self.templates[template_name]
        result = template.render(**variables)

        # NEW: Store in cache based on type
        if self.cache_type == "memory":
            self.cache.store(cache_key, result)
        elif self.cache_type == "redis":
            self.cache.set_cached(cache_key, result)

        return result
