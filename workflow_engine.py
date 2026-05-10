from typing import Any, Dict

from ai_engine import AIEngine


class WorkflowEngine:
    """Orchestrates AI workflow execution and surfaces a clean result dict."""

    def __init__(self, api_key: str):
        self.ai = AIEngine(api_key)

    def run(
        self,
        workflow_name: str,
        input_type: str,
        task_type: str,
        output_format: str,
        content: str,
    ) -> Dict[str, Any]:
        if not self._validate_input(content):
            return {
                "success": False,
                "error": "Input content is empty or too short to process.",
                "workflow_name": workflow_name,
            }

        try:
            output = self.ai.run_workflow(
                task_type=task_type,
                content=content,
                output_format=output_format,
            )
            return {
                "success": True,
                "output": output,
                "workflow_name": workflow_name,
                "input_type": input_type,
                "task_type": task_type,
            }
        except Exception as exc:
            return {
                "success": False,
                "error": str(exc),
                "workflow_name": workflow_name,
            }

    @staticmethod
    def _validate_input(content: str) -> bool:
        return bool(content and content.strip() and len(content.strip()) >= 10)
