#!/usr/bin/env python3
"""Python runner and input validator for llm-voice-realtime-conversational."""

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Dict, List

SKILL_SPEC: Dict[str, Any] = json.loads(r"""{
  "id": "188",
  "slug": "llm-voice-realtime-conversational",
  "title": "Low-Latency Real-Time Voice Agent Turn-Taking and Interruption",
  "description": "Engineers low-latency conversational voice agents covering streaming STT-LLM-TTS pipelines, Voice Activity Detection (VAD), barge-in interruption handling, and spoken-output formatting.",
  "category": "AI, LLM & Agent Engineering",
  "language": "en",
  "nd30Compliant": false,
  "inputsRequired": [
    {
      "field": "Latency Budget",
      "detail": "Target mouth-to-ear latency (typically 400 to 900 ms) and transport (WebRTC, SIP/WebSocket)."
    },
    {
      "field": "Architecture Choice",
      "detail": "Cascaded (VAD + Streaming STT + LLM + Streaming TTS) or native multimodal speech-to-speech."
    },
    {
      "field": "Interruption Policy",
      "detail": "Sensitivity of barge-in (ignore brief backchannels like 'uh-huh' vs. stop on real speech)."
    },
    {
      "field": "Domain & Tool Needs",
      "detail": "Whether the voice agent must call slow CRM/booking APIs mid-conversation."
    }
  ],
  "workflowSteps": [
    {
      "stepTitle": "Configure Streaming Audio Transport and VAD",
      "actions": [
        "Use WebRTC or low-jitter WebSockets with Opus/PCM frames and tune VAD endpointing thresholds (silence duration + semantic end-of-turn detector) to avoid cutting off thinking pauses.",
        "Buffer a short pre-roll (200 to 300 ms) so the first syllable of user speech is never clipped."
      ]
    },
    {
      "stepTitle": "Wire Streaming STT -> LLM -> Sentence-Chunked TTS",
      "actions": [
        "Stream LLM tokens into a clause/sentence splitter that dispatches complete phrases to TTS immediately rather than waiting for full completion.",
        "Keep system prompts and tool schemas compact to minimize LLM Time-to-First-Token (TTFT)."
      ]
    },
    {
      "stepTitle": "Implement Barge-In and Transcript Reconciliation",
      "actions": [
        "When VAD confirms user speech while the agent is speaking, immediately flush the outbound audio buffer and cancel in-flight TTS/LLM streams.",
        "Truncate the assistant's saved conversation history to only the words actually played to the user before interruption."
      ]
    },
    {
      "stepTitle": "Enforce Spoken-Text Normalization",
      "actions": [
        "Instruct the LLM to respond in concise 1-to-3 sentence turns with zero markdown, asterisks, tables, or raw URLs.",
        "Normalize phone numbers, currencies, and acronyms into speakable text before TTS synthesis."
      ]
    },
    {
      "stepTitle": "Handle Slow Tool Calls Gracefully",
      "actions": [
        "Emit a brief natural acknowledgment ('Let me check that for you...') before executing tools exceeding 500 ms.",
        "Measure mouth-to-ear p50 and p95 latency across real noisy audio samples."
      ]
    }
  ],
  "rules": [
    "Mouth-to-Ear Latency Budget: `Total_Latency = VAD_Endpointing (~250ms) + STT_Final (~100ms) + LLM_TTFT (~250ms) + TTS_TTFB (~150ms) <= 800ms`.",
    "Context Truncation Rule: On barge-in, never leave un-spoken LLM tokens in the chat history; the agent must not think it said something the user never heard.",
    "Spoken-Length Cap: Keep typical voice turns under 40 to 60 words unless the user explicitly asks for a detailed explanation."
  ],
  "pitfalls": [
    "Waiting for the full LLM response before calling TTS, adding 2 to 4 seconds of dead air.",
    "Using naive fixed-millisecond silence VAD, which interrupts users mid-sentence when they pause to breathe.",
    "Allowing the LLM to output markdown lists, URLs, or emojis that TTS reads aloud awkwardly."
  ],
  "checklist": [
    "Streaming audio pipeline diagram with per-stage latency budgets.",
    "Barge-in cancellation and spoken-transcript truncation handler.",
    "Voice-optimized system prompt and spoken-text normalizer.",
    "End-to-end latency and noisy-environment barge-in test report."
  ]
}""")


def build_template() -> Dict[str, str]:
    """Create starter JSON keyed by every required field."""
    return {item["field"]: "" for item in SKILL_SPEC["inputsRequired"]}


def validate_payload(payload: Dict[str, Any]) -> Dict[str, Any]:
    """Validate input JSON against required fields."""
    missing: List[str] = []
    present: List[str] = []
    for item in SKILL_SPEC["inputsRequired"]:
        field = item["field"]
        val = payload.get(field)
        if val is None or (isinstance(val, str) and not val.strip()):
            missing.append(field)
        else:
            present.append(field)
    total = len(SKILL_SPEC["inputsRequired"])
    score = round((len(present) / total) * 100, 1) if total else 100.0
    return {
        "skill": SKILL_SPEC["slug"],
        "ready": len(missing) == 0,
        "readinessPercent": score,
        "presentFields": present,
        "missingFields": missing,
    }


def render_runbook(payload: Dict[str, Any]) -> str:
    """Render structured Markdown runbook from supplied inputs."""
    lines = [
        f"# Runbook: [{SKILL_SPEC['id']}] {SKILL_SPEC['title']}",
        f"- Category: {SKILL_SPEC['category']}",
        "",
        "## Provided Inputs",
    ]
    for item in SKILL_SPEC["inputsRequired"]:
        field = item["field"]
        lines.append(f"- **{field}**: {payload.get(field, '<missing>')}")
    lines.append("")
    lines.append("## Workflow Steps")
    for idx, step in enumerate(SKILL_SPEC["workflowSteps"], start=1):
        lines.append(f"{idx}. **{step['stepTitle']}**")
        for act in step["actions"]:
            lines.append(f"   - {act}")
    lines.append("")
    lines.append("## Checklist")
    for chk in SKILL_SPEC["checklist"]:
        lines.append(f"- [ ] {chk}")
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description=f"Runner for {SKILL_SPEC['slug']}")
    parser.add_argument("--info", action="store_true")
    parser.add_argument("--checklist", action="store_true")
    parser.add_argument("--template", metavar="FILE")
    parser.add_argument("--validate", metavar="FILE")
    parser.add_argument("--runbook", metavar="FILE")
    args = parser.parse_args()

    if args.template:
        out_path = Path(args.template)
        out_path.write_text(json.dumps(build_template(), indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        print(f"Wrote starter input template to {out_path}")
        return 0
    if args.validate:
        data = json.loads(Path(args.validate).read_text(encoding="utf-8"))
        report = validate_payload(data)
        print(json.dumps(report, indent=2, ensure_ascii=False))
        return 0 if report["ready"] else 2
    if args.runbook:
        data = json.loads(Path(args.runbook).read_text(encoding="utf-8"))
        print(render_runbook(data))
        return 0
    if args.checklist:
        for idx, chk in enumerate(SKILL_SPEC["checklist"], start=1):
            print(f"{idx}. [ ] {chk}")
        return 0

    print(json.dumps({
        "id": SKILL_SPEC["id"],
        "slug": SKILL_SPEC["slug"],
        "title": SKILL_SPEC["title"],
        "category": SKILL_SPEC["category"],
        "requiredInputCount": len(SKILL_SPEC["inputsRequired"]),
        "workflowStepCount": len(SKILL_SPEC["workflowSteps"]),
    }, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
