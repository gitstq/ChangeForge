"""
AI enhancement module for ChangeForge.
Provides optional LLM-powered features for changelog automation.
"""

import json
import os
import urllib.request
import urllib.error
from typing import Dict, List, Optional


class AIEnhancer:
    """Optional AI-powered changelog enhancement."""

    def __init__(self, api_key: Optional[str] = None, model: str = "gpt-3.5-turbo"):
        self.api_key = api_key or os.environ.get("OPENAI_API_KEY")
        self.model = model
        self.base_url = os.environ.get(
            "OPENAI_BASE_URL",
            "https://api.openai.com/v1",
        )

    def is_configured(self) -> bool:
        """Check if AI enhancement is properly configured."""
        return bool(self.api_key)

    def generate_body(self, commit_message: str, kind: str) -> Optional[str]:
        """Generate a changelog body from a commit message using AI."""
        if not self.is_configured():
            return None

        prompt = (
            f"Convert this git commit message into a clear, concise changelog entry "
            f"for a '{kind}' change. Output only the changelog text, no explanation:\n\n"
            f"Commit: {commit_message}"
        )

        response = self._call_api(prompt)
        return response.strip() if response else None

    def improve_body(self, body: str, kind: str) -> Optional[str]:
        """Improve an existing changelog body using AI."""
        if not self.is_configured():
            return None

        prompt = (
            f"Improve this changelog entry for a '{kind}' change. "
            f"Make it clearer and more descriptive. Output only the improved text:\n\n"
            f"Original: {body}"
        )

        response = self._call_api(prompt)
        return response.strip() if response else None

    def categorize_change(self, body: str) -> Optional[str]:
        """Suggest a change kind based on the description."""
        if not self.is_configured():
            return None

        prompt = (
            "Categorize this change into one of these kinds: "
            "breaking, feature, fix, performance, refactor, docs, test, chore, ci, build. "
            "Output only the kind name, nothing else:\n\n"
            f"Change: {body}"
        )

        response = self._call_api(prompt)
        return response.strip().lower() if response else None

    def generate_release_summary(
        self, fragments: List[Dict], version: str
    ) -> Optional[str]:
        """Generate a release summary from all fragments."""
        if not self.is_configured():
            return None

        changes_text = "\n".join(
            f"- [{f.get('kind', 'chore')}] {f.get('body', '')}"
            for f in fragments
        )

        prompt = (
            f"Write a concise release summary for version {version} "
            f"based on these changes. Use a professional tone. "
            f"Output only the summary:\n\n{changes_text}"
        )

        response = self._call_api(prompt)
        return response.strip() if response else None

    def _call_api(self, prompt: str, max_tokens: int = 200) -> Optional[str]:
        """Call the OpenAI-compatible API."""
        if not self.api_key:
            return None

        url = f"{self.base_url}/chat/completions"
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.api_key}",
        }
        payload = {
            "model": self.model,
            "messages": [{"role": "user", "content": prompt}],
            "max_tokens": max_tokens,
            "temperature": 0.3,
        }

        try:
            req = urllib.request.Request(
                url,
                data=json.dumps(payload).encode("utf-8"),
                headers=headers,
                method="POST",
            )
            with urllib.request.urlopen(req, timeout=30) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                return data["choices"][0]["message"]["content"]
        except (urllib.error.URLError, KeyError, IndexError, json.JSONDecodeError):
            return None
