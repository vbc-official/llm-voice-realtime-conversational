# Low-Latency Real-Time Voice Agent Turn-Taking and Interruption (Xử lý lượt nói và ngắt lời độ trễ thấp cho Voice Agent thời gian thực)

> **Category / Danh mục:** AI, LLM & Agent Engineering | **Repository:** `vbc-official/llm-voice-realtime-conversational` | **License:** MIT

- **EN:** Engineers low-latency conversational voice agents covering streaming STT-LLM-TTS pipelines, Voice Activity Detection (VAD), barge-in interruption handling, and spoken-output formatting.
- **VI:** **Xử lý lượt nói và ngắt lời độ trễ thấp cho Voice Agent thời gian thực** - Xây dựng voice agent hội thoại độ trễ thấp gồm pipeline streaming STT-LLM-TTS, nhận diện giọng nói VAD, xử lý ngắt lời barge-in và định dạng câu nói tự nhiên.

---

## 1. Overview & Core Capabilities / Tổng quan & Chức năng

This bilingual SEO skill equips AI agents and practitioners with a complete, repeatable execution workflow for **Low-Latency Real-Time Voice Agent Turn-Taking and Interruption** (**Xử lý lượt nói và ngắt lời độ trễ thấp cho Voice Agent thời gian thực**):
1. **Input Schema Enforcement / Kiểm tra đầu vào:** Validates 4 required input fields before execution begins.
2. **Structured 5-Step Workflow / Quy trình 5 bước chuẩn:** Guides execution from discovery and standards checks through final deliverable generation.
3. **Guardrails & Quality Gate / Kiểm soát chất lượng:** Enforces domain rules, highlights common failure modes, and provides a 4-item verification checklist.

## 2. When to Use & Sample Prompts / Khi nào sử dụng & Câu lệnh mẫu

- Building real-time phone, WebRTC, or voice-assistant agents where response delay over ~800 ms feels unnatural.
- Fixing voice agents that talk over the user, fail to stop on barge-in, or read out markdown/URLs verbatim.
- Choosing between chained STT -> LLM -> TTS pipelines and native speech-to-speech models.

**Sample Prompts (EN / VI):**
- *"Use `llm-voice-realtime-conversational` to execute Low-Latency Real-Time Voice Agent Turn-Taking and Interruption for my current project."*
- *"Áp dụng skill `llm-voice-realtime-conversational` (Xử lý lượt nói và ngắt lời độ trễ thấp cho Voice Agent thời gian thực) cho dự án hiện tại và xuất checklist nghiệm thu."*
- *"Generate the required input template and verification checklist for Low-Latency Real-Time Voice Agent Turn-Taking and Interruption."*

## 3. Core Principles & Standards / Nguyên tắc & Tiêu chuẩn

- Stream every stage concurrently: partial STT transcripts -> streaming LLM tokens -> sentence-chunked TTS audio.
- Handle barge-in (user interruption) as a first-class state transition that immediately cancels TTS playback and truncates un-spoken assistant context.
- Format LLM output specifically for the ear: short sentences, no markdown/bullets/code blocks, and spoken-friendly numbers/dates.
- Offload slow tool calls to asynchronous background execution with natural filler acknowledgments.

## 4. Required Inputs / Dữ liệu đầu vào

| Input Field | Requirement & Format |
| :--- | :--- |
| **Latency Budget** | Target mouth-to-ear latency (typically 400 to 900 ms) and transport (WebRTC, SIP/WebSocket). |
| **Architecture Choice** | Cascaded (VAD + Streaming STT + LLM + Streaming TTS) or native multimodal speech-to-speech. |
| **Interruption Policy** | Sensitivity of barge-in (ignore brief backchannels like 'uh-huh' vs. stop on real speech). |
| **Domain & Tool Needs** | Whether the voice agent must call slow CRM/booking APIs mid-conversation. |

**Sample JSON Payload (`input.json`):**
```json
{
  "Latency Budget": "<Target mouth-to-ear latency (typically 400 to 90>",
  "Architecture Choice": "<Cascaded (VAD + Streaming STT + LLM + Streaming >",
  "Interruption Policy": "<Sensitivity of barge-in (ignore brief backchanne>",
  "Domain & Tool Needs": "<Whether the voice agent must call slow CRM/booki>"
}
```

## 5. Step-by-Step Workflow / Quy trình thực hiện từng bước

### Step 1: Configure Streaming Audio Transport and VAD
  - Use WebRTC or low-jitter WebSockets with Opus/PCM frames and tune VAD endpointing thresholds (silence duration + semantic end-of-turn detector) to avoid cutting off thinking pauses.
  - Buffer a short pre-roll (200 to 300 ms) so the first syllable of user speech is never clipped.

### Step 2: Wire Streaming STT -> LLM -> Sentence-Chunked TTS
  - Stream LLM tokens into a clause/sentence splitter that dispatches complete phrases to TTS immediately rather than waiting for full completion.
  - Keep system prompts and tool schemas compact to minimize LLM Time-to-First-Token (TTFT).

### Step 3: Implement Barge-In and Transcript Reconciliation
  - When VAD confirms user speech while the agent is speaking, immediately flush the outbound audio buffer and cancel in-flight TTS/LLM streams.
  - Truncate the assistant's saved conversation history to only the words actually played to the user before interruption.

### Step 4: Enforce Spoken-Text Normalization
  - Instruct the LLM to respond in concise 1-to-3 sentence turns with zero markdown, asterisks, tables, or raw URLs.
  - Normalize phone numbers, currencies, and acronyms into speakable text before TTS synthesis.

### Step 5: Handle Slow Tool Calls Gracefully
  - Emit a brief natural acknowledgment ('Let me check that for you...') before executing tools exceeding 500 ms.
  - Measure mouth-to-ear p50 and p95 latency across real noisy audio samples.

## 6. Rules, Formulas & Guardrails / Quy tắc & Định mức kiểm soát

- Mouth-to-Ear Latency Budget: `Total_Latency = VAD_Endpointing (~250ms) + STT_Final (~100ms) + LLM_TTFT (~250ms) + TTS_TTFB (~150ms) <= 800ms`.
- Context Truncation Rule: On barge-in, never leave un-spoken LLM tokens in the chat history; the agent must not think it said something the user never heard.
- Spoken-Length Cap: Keep typical voice turns under 40 to 60 words unless the user explicitly asks for a detailed explanation.

## 7. Common Pitfalls & Verification Checklist / Lỗi thường gặp & Checklist nghiệm thu

### Common Pitfalls to Avoid
- [!] Waiting for the full LLM response before calling TTS, adding 2 to 4 seconds of dead air.
- [!] Using naive fixed-millisecond silence VAD, which interrupts users mid-sentence when they pause to breathe.
- [!] Allowing the LLM to output markdown lists, URLs, or emojis that TTS reads aloud awkwardly.

### Verification Checklist
- [ ] Streaming audio pipeline diagram with per-stage latency budgets.
- [ ] Barge-in cancellation and spoken-transcript truncation handler.
- [ ] Voice-optimized system prompt and spoken-text normalizer.
- [ ] End-to-end latency and noisy-environment barge-in test report.

## 8. Installation & Repository Layout / Hướng dẫn Cài đặt & Cấu trúc Kho

### Quick Install / Cài đặt nhanh
```bash
git clone https://github.com/vbc-official/llm-voice-realtime-conversational.git
```

- **Antigravity Plugin:** Copy this repository into `%USERPROFILE%\.gemini\config\plugins\llm-voice-realtime-conversational` (Windows) or `~/.gemini/config/plugins/llm-voice-realtime-conversational` (macOS/Linux).
- **Standalone Skill (Antigravity / Claude Code / Codex / Cursor / Gemini CLI):** Copy `skills/llm-voice-realtime-conversational/` into `.agents/skills/llm-voice-realtime-conversational` or `.claude/skills/llm-voice-realtime-conversational`.

### Repository Layout / Cấu trúc tệp
```text
llm-voice-realtime-conversational/
├── SKILL.md                              # Bilingual EN/VI agent instruction specification
├── skills/llm-voice-realtime-conversational/SKILL.md         # Plugin-compatible skill path
├── plugin.json                           # Antigravity plugin manifest
├── README.md                             # Bilingual EN/VI user & SEO guide
└── assets/icon.svg
```

## License / Giấy phép

MIT License - Copyright (c) 2026 Vietnam Enterprise Community Development Co., Ltd. (VBC).
