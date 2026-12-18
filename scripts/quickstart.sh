#!/usr/bin/env bash
set -euo pipefail

SKILL_ID="188"
SKILL_SLUG="llm-voice-realtime-conversational"
REPO_URL="https://github.com/vbc-official/llm-voice-realtime-conversational.git"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

show_help() {
  cat <<EOF
Usage: bash scripts/quickstart.sh [--info | --inputs | --checklist | --template FILE | --validate FILE | --install DIR]
Skill: [${SKILL_ID}] ${SKILL_SLUG}
EOF
}

show_info() {
  printf 'Skill ID: %s\n' "${SKILL_ID}"
  printf 'Slug:     %s\n' "${SKILL_SLUG}"
  printf 'Repo:     %s\n' "${REPO_URL}"
}

show_inputs() {
  printf 'Required inputs for %s:\n' "${SKILL_SLUG}"
  printf '  - %s: %s\n' "Latency Budget" "Target mouth-to-ear latency (typically 400 to 900 ms) and transport (WebRTC, SIP/WebSocket)."
  printf '  - %s: %s\n' "Architecture Choice" "Cascaded (VAD + Streaming STT + LLM + Streaming TTS) or native multimodal speech-to-speech."
  printf '  - %s: %s\n' "Interruption Policy" "Sensitivity of barge-in (ignore brief backchannels like 'uh-huh' vs. stop on real speech)."
  printf '  - %s: %s\n' "Domain & Tool Needs" "Whether the voice agent must call slow CRM/booking APIs mid-conversation."
}

show_checklist() {
  printf 'Verification checklist for %s:\n' "${SKILL_SLUG}"
  printf '%s\n' "1. [ ] Streaming audio pipeline diagram with per-stage latency budgets."
  printf '%s\n' "2. [ ] Barge-in cancellation and spoken-transcript truncation handler."
  printf '%s\n' "3. [ ] Voice-optimized system prompt and spoken-text normalizer."
  printf '%s\n' "4. [ ] End-to-end latency and noisy-environment barge-in test report."
}

MODE="${1:---info}"
case "${MODE}" in
  --help|-h) show_help ;;
  --info) show_info ;;
  --inputs) show_inputs ;;
  --checklist) show_checklist ;;
  --template)
    OUT_FILE="${2:-input-template.json}"
    if command -v python >/dev/null 2>&1; then python "${SCRIPT_DIR}/run_skill.py" --template "${OUT_FILE}"; else node "${SCRIPT_DIR}/validate_skill.js" --template "${OUT_FILE}"; fi
    ;;
  --validate)
    IN_FILE="${2:?Missing input JSON file path}"
    if command -v python >/dev/null 2>&1; then python "${SCRIPT_DIR}/run_skill.py" --validate "${IN_FILE}"; else node "${SCRIPT_DIR}/validate_skill.js" --validate "${IN_FILE}"; fi
    ;;
  --install)
    TARGET_DIR="${2:-.agents/skills/${SKILL_SLUG}}"
    git clone "${REPO_URL}" "${TARGET_DIR}"
    ;;
  *)
    show_help
    exit 1
    ;;
esac
