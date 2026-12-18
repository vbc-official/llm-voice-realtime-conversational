---
name: llm-voice-realtime-conversational
description: >-
  Use when: Building real-time phone, WebRTC, or voice-assistant agents where response delay over ~800 ms feels unnatural. Engineers low-latency conversational voice agents covering streaming STT-LLM-TTS pipelines, Voice Activity Detection (VAD), barge-in interruption handling, and spoken-output formatting. Produces: Streaming audio pipeline diagram with per-stage latency budgets. | Kích hoạt khi cần: Xử lý lượt nói và ngắt lời độ trễ thấp cho Voice Agent thời gian thực - Xây dựng voice agent hội thoại độ trễ thấp gồm pipeline streaming STT-LLM-TTS, nhận diện giọng nói VAD, xử lý ngắt lời barge-in và định dạng câu nói tự nhiên..
---

# Low-Latency Real-Time Voice Agent Turn-Taking and Interruption (Xử lý lượt nói và ngắt lời độ trễ thấp cho Voice Agent thời gian thực)

> **Language Rule / Quy tắc ngôn ngữ:** Respond in the user's language (English or Vietnamese) or bilingually when requested.
> **Category / Danh mục:** AI, LLM & Agent Engineering | **Repository:** `vbc-official/llm-voice-realtime-conversational`
> **VI Summary:** Xây dựng voice agent hội thoại độ trễ thấp gồm pipeline streaming STT-LLM-TTS, nhận diện giọng nói VAD, xử lý ngắt lời barge-in và định dạng câu nói tự nhiên.

## 1. When to Use / Khi nào kích hoạt
- Building real-time phone, WebRTC, or voice-assistant agents where response delay over ~800 ms feels unnatural.
- Fixing voice agents that talk over the user, fail to stop on barge-in, or read out markdown/URLs verbatim.
- Choosing between chained STT -> LLM -> TTS pipelines and native speech-to-speech models.

## 2. Core Principles & Standards / Nguyên tắc & Tiêu chuẩn
- Stream every stage concurrently: partial STT transcripts -> streaming LLM tokens -> sentence-chunked TTS audio.
- Handle barge-in (user interruption) as a first-class state transition that immediately cancels TTS playback and truncates un-spoken assistant context.
- Format LLM output specifically for the ear: short sentences, no markdown/bullets/code blocks, and spoken-friendly numbers/dates.
- Offload slow tool calls to asynchronous background execution with natural filler acknowledgments.

## 3. Required Inputs / Dữ liệu đầu vào
| Input Field | Requirement & Format |
| :--- | :--- |
| **Latency Budget** | Target mouth-to-ear latency (typically 400 to 900 ms) and transport (WebRTC, SIP/WebSocket). |
| **Architecture Choice** | Cascaded (VAD + Streaming STT + LLM + Streaming TTS) or native multimodal speech-to-speech. |
| **Interruption Policy** | Sensitivity of barge-in (ignore brief backchannels like 'uh-huh' vs. stop on real speech). |
| **Domain & Tool Needs** | Whether the voice agent must call slow CRM/booking APIs mid-conversation. |

## 4. Step-by-Step Workflow / Quy trình thực hiện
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

## 5. Rules, Formulas & Guardrails / Quy tắc kiểm soát
- Mouth-to-Ear Latency Budget: `Total_Latency = VAD_Endpointing (~250ms) + STT_Final (~100ms) + LLM_TTFT (~250ms) + TTS_TTFB (~150ms) <= 800ms`.
- Context Truncation Rule: On barge-in, never leave un-spoken LLM tokens in the chat history; the agent must not think it said something the user never heard.
- Spoken-Length Cap: Keep typical voice turns under 40 to 60 words unless the user explicitly asks for a detailed explanation.

## 6. Common Pitfalls & Verification Checklist / Lỗi thường gặp & Checklist nghiệm thu
### Common Pitfalls to Avoid
- [!] Waiting for the full LLM response before calling TTS, adding 2 to 4 seconds of dead air.
- [!] Using naive fixed-millisecond silence VAD, which interrupts users mid-sentence when they pause to breathe.
- [!] Allowing the LLM to output markdown lists, URLs, or emojis that TTS reads aloud awkwardly.

### Verification Checklist
- [ ] Streaming audio pipeline diagram with per-stage latency budgets.
- [ ] Barge-in cancellation and spoken-transcript truncation handler.
- [ ] Voice-optimized system prompt and spoken-text normalizer.
- [ ] End-to-end latency and noisy-environment barge-in test report.
