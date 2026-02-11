import asyncio
import json
import subprocess
import os
from typing import List, Dict, Any

from schemas.review_schema import Severity
from core.logger import get_logger

logger = get_logger(__name__)

SEVERITY_MAP_PYLINT = {
    "C": Severity.LOW,
    "R": Severity.LOW,
    "W": Severity.MEDIUM,
    "E": Severity.HIGH,
    "F": Severity.HIGH,
}

SEVERITY_MAP_BANDIT = {
    "LOW": Severity.LOW,
    "MEDIUM": Severity.MEDIUM,
    "HIGH": Severity.HIGH,
}


async def run_static_analysis(files: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    all_issues = []

    python_files = [f for f in files if f["extension"] == ".py"]
    js_ts_files = [f for f in files if f["extension"] in {".js", ".ts"}]

    if python_files:
        pylint_issues = await _run_pylint(python_files)
        all_issues.extend(pylint_issues)

        bandit_issues = await _run_bandit(python_files)
        all_issues.extend(bandit_issues)

    if js_ts_files:
        eslint_issues = await _run_eslint(js_ts_files)
        all_issues.extend(eslint_issues)

    logger.info(
        "Static analysis complete",
        extra={"extra_data": {"total_issues": len(all_issues)}},
    )
    return all_issues


async def _run_pylint(files: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    issues = []
    file_paths = [f["absolute_path"] for f in files]

    try:
        proc = await asyncio.create_subprocess_exec(
            "pylint",
            "--output-format=json",
            "--disable=all",
            "--enable=E,W,C,R",
            "--max-line-length=120",
            *file_paths,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
        )
        stdout, stderr = await asyncio.wait_for(proc.communicate(), timeout=60)

        if stdout:
            try:
                results = json.loads(stdout.decode("utf-8", errors="replace"))
                path_map = {f["absolute_path"]: f["relative_path"] for f in files}

                for item in results:
                    abs_path = item.get("path", "")
                    rel_path = path_map.get(abs_path, abs_path)
                    msg_type = item.get("type", "C")[0].upper()
                    severity = SEVERITY_MAP_PYLINT.get(msg_type, Severity.LOW)

                    issues.append({
                        "file": rel_path,
                        "severity": severity.value,
                        "category": "Style" if msg_type in ("C", "R") else "Maintainability",
                        "line": item.get("line", 0),
                        "description": f"[pylint {item.get('message-id', '')}] {item.get('message', '')}",
                        "suggested_fix": item.get("message", "Review this code"),
                        "confidence": 0.8,
                        "source": "pylint",
                    })
            except json.JSONDecodeError:
                logger.warning("Failed to parse pylint output")

    except FileNotFoundError:
        logger.warning("pylint not found, skipping Python lint analysis")
    except asyncio.TimeoutError:
        logger.warning("pylint timed out")
    except Exception as e:
        logger.error(f"pylint error: {str(e)}")

    return issues


async def _run_bandit(files: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    issues = []
    file_paths = [f["absolute_path"] for f in files]

    try:
        proc = await asyncio.create_subprocess_exec(
            "bandit",
            "-f", "json",
            "-ll",
            *file_paths,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
        )
        stdout, stderr = await asyncio.wait_for(proc.communicate(), timeout=60)

        if stdout:
            try:
                results = json.loads(stdout.decode("utf-8", errors="replace"))
                path_map = {f["absolute_path"]: f["relative_path"] for f in files}

                for item in results.get("results", []):
                    abs_path = item.get("filename", "")
                    rel_path = path_map.get(abs_path, abs_path)
                    sev = item.get("issue_severity", "LOW").upper()
                    severity = SEVERITY_MAP_BANDIT.get(sev, Severity.LOW)
                    conf = item.get("issue_confidence", "LOW").upper()
                    conf_score = {"HIGH": 0.9, "MEDIUM": 0.7, "LOW": 0.5}.get(conf, 0.5)

                    issues.append({
                        "file": rel_path,
                        "severity": severity.value,
                        "category": "Security",
                        "line": item.get("line_number", 0),
                        "description": f"[bandit {item.get('test_id', '')}] {item.get('issue_text', '')}",
                        "suggested_fix": item.get("issue_text", "Review security concern"),
                        "confidence": conf_score,
                        "source": "bandit",
                    })
            except json.JSONDecodeError:
                logger.warning("Failed to parse bandit output")

    except FileNotFoundError:
        logger.warning("bandit not found, skipping security analysis")
    except asyncio.TimeoutError:
        logger.warning("bandit timed out")
    except Exception as e:
        logger.error(f"bandit error: {str(e)}")

    return issues


async def _run_eslint(files: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    issues = []
    file_paths = [f["absolute_path"] for f in files]

    try:
        proc = await asyncio.create_subprocess_exec(
            "npx", "eslint",
            "--format=json",
            "--no-eslintrc",
            *file_paths,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
        )
        stdout, stderr = await asyncio.wait_for(proc.communicate(), timeout=60)

        if stdout:
            try:
                results = json.loads(stdout.decode("utf-8", errors="replace"))
                path_map = {f["absolute_path"]: f["relative_path"] for f in files}

                for file_result in results:
                    abs_path = file_result.get("filePath", "")
                    rel_path = path_map.get(abs_path, abs_path)

                    for msg in file_result.get("messages", []):
                        eslint_severity = msg.get("severity", 1)
                        if eslint_severity == 2:
                            severity = Severity.HIGH
                        else:
                            severity = Severity.MEDIUM

                        issues.append({
                            "file": rel_path,
                            "severity": severity.value,
                            "category": "Style",
                            "line": msg.get("line", 0),
                            "description": f"[eslint {msg.get('ruleId', '')}] {msg.get('message', '')}",
                            "suggested_fix": msg.get("message", "Fix ESLint issue"),
                            "confidence": 0.75,
                            "source": "eslint",
                        })
            except json.JSONDecodeError:
                logger.warning("Failed to parse eslint output")

    except FileNotFoundError:
        logger.warning("eslint/npx not found, skipping JS/TS lint analysis")
    except asyncio.TimeoutError:
        logger.warning("eslint timed out")
    except Exception as e:
        logger.error(f"eslint error: {str(e)}")

    return issues
