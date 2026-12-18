#!/usr/bin/env node
"use strict";

const fs = require("fs");
const path = require("path");

const SKILL_SPEC = {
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
};

function buildTemplate() {
  const tpl = {};
  for (const item of SKILL_SPEC.inputsRequired) {
    tpl[item.field] = "";
  }
  return tpl;
}

function validateInput(payload) {
  const present = [];
  const missing = [];
  for (const item of SKILL_SPEC.inputsRequired) {
    const val = payload[item.field];
    if (val === undefined || val === null || String(val).trim() === "") missing.push(item.field);
    else present.push(item.field);
  }
  const total = SKILL_SPEC.inputsRequired.length;
  const score = total > 0 ? Math.round((present.length / total) * 1000) / 10 : 100;
  return { slug: SKILL_SPEC.slug, ready: missing.length === 0, readinessPercent: score, presentFields: present, missingFields: missing };
}

function renderFullPlaybook(payload) {
  const val = validateInput(payload || {});
  const out = [
    `# Playbook: [${SKILL_SPEC.id}] ${SKILL_SPEC.title}`,
    `Ready: ${val.ready} (${val.readinessPercent}%)`,
    "",
    "## Steps",
  ];
  SKILL_SPEC.workflowSteps.forEach((s, i) => {
    out.push(`${i + 1}. ${s.stepTitle}`);
    s.actions.forEach((a) => out.push(`   - ${a}`));
  });
  out.push("", "## Rules");
  SKILL_SPEC.rules.forEach((r) => out.push(`- ${r}`));
  return out.join("\n");
}

function main() {
  const args = process.argv.slice(2);
  const tplIdx = args.indexOf("--template");
  if (tplIdx !== -1 && args[tplIdx + 1]) {
    const target = path.resolve(args[tplIdx + 1]);
    fs.writeFileSync(target, JSON.stringify(buildTemplate(), null, 2) + "\n", "utf8");
    console.log("Created template:", target);
    return;
  }
  const valIdx = args.indexOf("--validate");
  if (valIdx !== -1 && args[valIdx + 1]) {
    const result = validateInput(JSON.parse(fs.readFileSync(path.resolve(args[valIdx + 1]), "utf8")));
    console.log(JSON.stringify(result, null, 2));
    if (!result.ready) process.exitCode = 2;
    return;
  }
  if (args.includes("--checklist")) {
    SKILL_SPEC.checklist.forEach((item, i) => console.log(`${i + 1}. [ ] ${item}`));
    return;
  }
  console.log(JSON.stringify({
    id: SKILL_SPEC.id,
    slug: SKILL_SPEC.slug,
    title: SKILL_SPEC.title,
    category: SKILL_SPEC.category,
    requiredFields: SKILL_SPEC.inputsRequired.map((x) => x.field),
  }, null, 2));
}

if (require.main === module) {
  main();
}

module.exports = { SKILL_SPEC, buildTemplate, validateInput };
