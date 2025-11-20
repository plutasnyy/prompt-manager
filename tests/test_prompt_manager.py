"""Tests for the base Prompt Manager."""
from pathlib import Path
import pytest
from jinja2 import UndefinedError
from src.prompt_manager import PromptManager


def load_template(name: str) -> str:
    """Load a template from the templates directory."""
    template_path = Path(__file__).parent.parent / "src" / "templates" / f"{name}.jinja2"
    return template_path.read_text()


def test_code_review_template():
    """Test code review template formatting."""
    manager = PromptManager()
    manager.add_template("code_review", load_template("code_review"))
    
    result = manager.get_prompt(
        "code_review",
        {
            "language": "Python",
            "code": "def calc(x,y):\n    return x+y"
        }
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
