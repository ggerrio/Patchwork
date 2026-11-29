from typing import TypedDict


class AgentState(TypedDict, total=False):
    incident_id: str
    repo_owner: str
    repo_name: str
    base_branch: str
    error_type: str
    error_message: str
    stack_trace: str

    target_file: str
    target_symbol: str
    target_line: int

    file_contents: dict[str, str]
    semantic_neighbors: list[dict[str, object]]

    proposed_files: dict[str, str]
    proposed_diff: str
    patch_explanation: str
    guardrail_passed: bool
    guardrail_error: str | None

    sandbox_passed: bool
    sandbox_stdout: str
    sandbox_stderr: str
    retry_count: int
    max_retries: int

    total_tokens: int
    final_status: str
