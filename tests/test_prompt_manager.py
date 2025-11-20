"""Tests for the base Prompt Manager."""

from pathlib import Path
import pytest
from jinja2 import UndefinedError
from src.prompt_manager import PromptManager


def load_template(name: str) -> str:
    """Load a template from the templates directory."""
    template_path = (
        Path(__file__).parent.parent / "src" / "templates" / f"{name}.jinja2"
    )
    return template_path.read_text()


def test_code_review_template():
    """Test code review template formatting."""
    manager = PromptManager()
    manager.add_template("code_review", load_template("code_review"))

    result = manager.get_prompt(
        "code_review", {"language": "Python", "code": "def calc(x,y):\n    return x+y"}
    )

    assert "Python" in result
    assert "def calc(x,y):" in result
    assert "Code quality" in result


def test_missing_template():
    """Test error when template not found."""
    manager = PromptManager()

    with pytest.raises(ValueError, match="not found"):
        manager.get_prompt("nonexistent", {})


def test_missing_variables():
    """Test error when required variables are missing."""
    manager = PromptManager()
    manager.add_template("code_review", load_template("code_review"))

    with pytest.raises(UndefinedError):
        manager.get_prompt("code_review", {"language": "Python"})  # Missing 'code'


def test_cache_hit_memory():
    """Test that cache returns same result on second call."""
    manager = PromptManager(cache_type="memory")
    manager.add_template("code_review", load_template("code_review"))

    variables = {"language": "Python", "code": "def calc(x,y):\n    return x+y"}

    # First call - cache miss
    result1 = manager.get_prompt("code_review", variables)

    # Second call - cache hit
    result2 = manager.get_prompt("code_review", variables)

    assert result1 == result2
    assert "Python" in result1


def test_cache_different_inputs():
    """Test that different inputs produce different cached results."""
    manager = PromptManager(cache_type="memory")
    manager.add_template("code_review", load_template("code_review"))

    result1 = manager.get_prompt(
        "code_review", {"language": "Python", "code": "def add(a,b): return a+b"}
    )

    result2 = manager.get_prompt(
        "code_review",
        {"language": "JavaScript", "code": "function add(a,b) { return a+b; }"},
    )

    assert result1 != result2
    assert "Python" in result1
    assert "JavaScript" in result2


def test_redis_cache():
    """Test Redis cache interface."""
    manager = PromptManager(cache_type="redis")
    manager.add_template("code_review", load_template("code_review"))

    variables = {"language": "JavaScript", "code": "function add(a,b) { return a+b; }"}

    result1 = manager.get_prompt("code_review", variables)
    result2 = manager.get_prompt("code_review", variables)

    assert result1 == result2
    assert "JavaScript" in result1


def test_cache_key_generation():
    """Test that cache keys are generated correctly."""
    manager = PromptManager(cache_type="memory")
    manager.add_template("code_review", load_template("code_review"))

    # Same variables in different order should produce same result
    variables1 = {"code": "x = 1", "language": "Python"}
    variables2 = {"language": "Python", "code": "x = 1"}

    result1 = manager.get_prompt("code_review", variables1)
    result2 = manager.get_prompt("code_review", variables2)

    assert result1 == result2
