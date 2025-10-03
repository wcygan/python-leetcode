#!/usr/bin/env python3
"""
Script to fetch LeetCode problem and set up directory structure with solution.py

Usage: python scripts/setup_problem.py <leetcode-url>
Example: python scripts/setup_problem.py https://leetcode.com/problems/permutations/
"""

import argparse
import re
import sys
from pathlib import Path
from typing import Literal

import requests


class ProblemInfo:
    def __init__(
        self,
        number: int,
        title: str,
        title_slug: str,
        difficulty: Literal["Easy", "Medium", "Hard"],
        description: str,
        url: str,
        python_code: str,
    ):
        self.number = number
        self.title = title
        self.title_slug = title_slug
        self.difficulty = difficulty
        self.description = description
        self.url = url
        self.python_code = python_code


def extract_problem_slug(url: str) -> str:
    """Extract problem slug from LeetCode URL."""
    match = re.search(r"/problems/([^/]+)", url)
    if not match:
        raise ValueError(f"Invalid LeetCode URL: {url}")
    return match.group(1)


def fetch_problem_info(problem_slug: str) -> ProblemInfo:
    """Fetch problem information from LeetCode GraphQL API."""
    query = """
    query questionData($titleSlug: String!) {
      question(titleSlug: $titleSlug) {
        questionId
        title
        titleSlug
        difficulty
        content
        codeSnippets {
          lang
          code
        }
      }
    }
    """

    response = requests.post(
        "https://leetcode.com/graphql",
        json={"query": query, "variables": {"titleSlug": problem_slug}},
        headers={
            "Content-Type": "application/json",
            "User-Agent": "Mozilla/5.0 (compatible; LeetCode Problem Fetcher)",
        },
        timeout=10,
    )

    if not response.ok:
        raise RuntimeError(f"Failed to fetch problem: {response.status_text}")

    data = response.json()

    if not data.get("data", {}).get("question"):
        raise RuntimeError(f"Problem not found: {problem_slug}")

    question = data["data"]["question"]
    code_snippets = question.get("codeSnippets", [])
    python3_snippet = next(
        (snippet for snippet in code_snippets if snippet["lang"] == "Python3"), None
    )

    return ProblemInfo(
        number=int(question["questionId"]),
        title=question["title"],
        title_slug=question["titleSlug"],
        difficulty=question["difficulty"],
        description=question["content"],
        url=f"https://leetcode.com/problems/{problem_slug}/",
        python_code=python3_snippet["code"] if python3_snippet else "",
    )


def format_description(description: str) -> str:
    """Convert HTML description to plain text for docstring."""
    # Basic HTML to text conversion
    text = re.sub(r"<[^>]*>", "", description)
    text = (
        text.replace("&lt;", "<")
        .replace("&gt;", ">")
        .replace("&amp;", "&")
        .replace("&quot;", '"')
        .replace("&#39;", "'")
        .replace("&nbsp;", " ")
        .replace("&ndash;", "-")
        .replace("&mdash;", "—")
        .replace("&ldquo;", '"')
        .replace("&rdquo;", '"')
        .replace("&lsquo;", "'")
        .replace("&rsquo;", "'")
    )

    # Format as docstring
    lines = [line.strip() for line in text.split("\n") if line.strip()]
    return "\n".join(lines[:10])  # Limit description length


def generate_solution_py(problem_info: ProblemInfo) -> str:
    """Generate solution.py content."""
    description = format_description(problem_info.description)

    # Ensure code has proper indentation and pass statement if empty
    code = problem_info.python_code.strip()

    # Uncomment data structure definitions (ListNode, TreeNode, etc.)
    code = code.replace("# class ListNode:", "class ListNode:")
    code = code.replace("# class TreeNode:", "class TreeNode:")
    code = code.replace("#     def __init__", "    def __init__")
    code = code.replace("#         self.", "        self.")

    if code and not code.rstrip().endswith(("pass", "...", "return")):
        # Add pass to empty method bodies
        lines = code.split("\n")
        fixed_lines = []
        for i, line in enumerate(lines):
            fixed_lines.append(line)
            # If this line ends with ":" and next line is blank or outdented, add pass
            if line.rstrip().endswith(":"):
                if i + 1 >= len(lines) or (i + 1 < len(lines) and not lines[i + 1].strip()):
                    indent = len(line) - len(line.lstrip()) + 4
                    fixed_lines.append(" " * indent + "pass")
        code = "\n".join(fixed_lines)

    # Detect if we need typing imports
    needs_typing = any(
        type_hint in code for type_hint in ["List[", "Dict[", "Set[", "Optional[", "Tuple["]
    )
    typing_import = (
        "from typing import List, Dict, Set, Optional, Tuple\n\n" if needs_typing else ""
    )

    return f'''"""
{problem_info.number}. {problem_info.title}

Difficulty: {problem_info.difficulty}
URL: {problem_info.url}

{description}
"""

{typing_import}
{code}
'''


def generate_test_py(problem_info: ProblemInfo, module_path: str) -> str:
    """Generate test_solution.py content."""
    return f'''"""Tests for {problem_info.number}. {problem_info.title}"""

import pytest

from {module_path} import Solution


class TestSolution:
    def setup_method(self):
        self.solution = Solution()

    def test_example1(self):
        # TODO: Add test cases
        pass
'''


def setup_problem(url: str) -> None:
    """Main function to set up LeetCode problem directory and files."""
    print(f"🔍 Fetching problem from: {url}")

    problem_slug = extract_problem_slug(url)
    problem_info = fetch_problem_info(problem_slug)

    print(f"📝 Found: {problem_info.number}. {problem_info.title} ({problem_info.difficulty})")

    difficulty_lower = problem_info.difficulty.lower()
    # Replace hyphens with underscores for valid Python module names
    safe_slug = problem_info.title_slug.replace("-", "_")
    directory_name = f"q{problem_info.number}_{safe_slug}"

    # Create solution directory
    base_dir = Path("problems")
    problem_dir = base_dir / difficulty_lower / directory_name
    problem_dir.mkdir(parents=True, exist_ok=True)

    print(f"📁 Creating directory: {problem_dir}")

    # Create __init__.py files for proper package structure
    (base_dir / difficulty_lower / "__init__.py").touch(exist_ok=True)
    (problem_dir / "__init__.py").touch(exist_ok=True)

    # Generate solution.py
    solution_path = problem_dir / "solution.py"
    solution_content = generate_solution_py(problem_info)

    print(f"📄 Creating: {solution_path}")
    solution_path.write_text(solution_content)

    # Create test directory and file
    test_base_dir = Path("tests")
    test_dir = test_base_dir / difficulty_lower / directory_name
    test_dir.mkdir(parents=True, exist_ok=True)

    (test_base_dir / difficulty_lower / "__init__.py").touch(exist_ok=True)
    (test_dir / "__init__.py").touch(exist_ok=True)

    module_path = f"problems.{difficulty_lower}.{directory_name}.solution"
    test_content = generate_test_py(problem_info, module_path)
    test_path = test_dir / "test_solution.py"

    print(f"🧪 Creating test: {test_path}")
    test_path.write_text(test_content)

    print(f"✅ Successfully set up: {problem_info.number}. {problem_info.title}")
    print(f"📂 Location: {problem_dir}")
    print("\nNext steps:")
    print(f"  1. Edit {solution_path}")
    print(f"  2. Run tests: pytest {test_path}")


def main():
    parser = argparse.ArgumentParser(description="Set up LeetCode problem directory structure")
    parser.add_argument("url", help="LeetCode problem URL")

    args = parser.parse_args()

    try:
        setup_problem(args.url)
    except Exception as e:
        print(f"❌ Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
