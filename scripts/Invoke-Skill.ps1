<#
.SYNOPSIS
PowerShell runner for standalone skill repository llm-voice-realtime-conversational.
#>
[CmdletBinding()]
param(
    [ValidateSet('Info', 'Checklist', 'Template', 'Validate', 'InstallLocal')]
    [string]$Mode = 'Info',
    [string]$Path = '',
    [string]$TargetDir = '.agents/skills/llm-voice-realtime-conversational'
)

$ErrorActionPreference = 'Stop'
$SkillId = '188'
$SkillSlug = 'llm-voice-realtime-conversational'
$RepoUrl = 'https://github.com/vbc-official/llm-voice-realtime-conversational.git'

$RequiredInputs = @(
    @{ Field = 'Latency Budget'; Detail = 'Target mouth-to-ear latency (typically 400 to 900 ms) and transport (WebRTC, SIP/WebSocket).' },
    @{ Field = 'Architecture Choice'; Detail = 'Cascaded (VAD + Streaming STT + LLM + Streaming TTS) or native multimodal speech-to-speech.' },
    @{ Field = 'Interruption Policy'; Detail = 'Sensitivity of barge-in (ignore brief backchannels like ''uh-huh'' vs. stop on real speech).' },
    @{ Field = 'Domain & Tool Needs'; Detail = 'Whether the voice agent must call slow CRM/booking APIs mid-conversation.' }
)
$Checklist = @(
    'Streaming audio pipeline diagram with per-stage latency budgets.',
    'Barge-in cancellation and spoken-transcript truncation handler.',
    'Voice-optimized system prompt and spoken-text normalizer.',
    'End-to-end latency and noisy-environment barge-in test report.'
)

switch ($Mode) {
    'Info' {
        [PSCustomObject]@{
            Id = $SkillId
            Slug = $SkillSlug
            Title = 'Low-Latency Real-Time Voice Agent Turn-Taking and Interruption'
            Category = 'AI, LLM & Agent Engineering'
            RequiredInputs = $RequiredInputs.Count
            ChecklistItems = $Checklist.Count
            CloneCommand = "git clone $RepoUrl $TargetDir"
        } | Format-List
    }
    'Checklist' {
        for ($i = 0; $i -lt $Checklist.Count; $i++) {
            Write-Output ("{0}. [ ] {1}" -f ($i + 1), $Checklist[$i])
        }
    }
    'Template' {
        $outPath = if ($Path) { $Path } else { "$SkillSlug-input.json" }
        $tpl = [ordered]@{}
        foreach ($item in $RequiredInputs) { $tpl[$item.Field] = '' }
        $tpl | ConvertTo-Json -Depth 4 | Set-Content -Path $outPath -Encoding UTF8
        Write-Output "Created template at $outPath"
    }
    'Validate' {
        if (-not $Path -or -not (Test-Path $Path)) { throw "Provide an existing JSON file via -Path." }
        $payload = Get-Content -Path $Path -Raw -Encoding UTF8 | ConvertFrom-Json
        $missing = @()
        $present = @()
        foreach ($item in $RequiredInputs) {
            $f = $item.Field
            $val = $payload.$f
            if ($null -eq $val -or [string]::IsNullOrWhiteSpace([string]$val)) { $missing += $f } else { $present += $f }
        }
        [PSCustomObject]@{ Skill = $SkillSlug; Ready = ($missing.Count -eq 0); Present = $present; Missing = $missing } | ConvertTo-Json -Depth 4
        if ($missing.Count -gt 0) { exit 2 }
    }
    'InstallLocal' {
        git clone $RepoUrl $TargetDir
    }
}
