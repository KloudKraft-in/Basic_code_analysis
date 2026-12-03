# ITIL Tier-3 Developer Escalation Report - PRD-INC-303

**Severity:** <<FILL>> | **Trace ID:** <<FILL>> | **Date:** <<FILL: incident date>>

## 1. Executive Incident Summary
<<FILL: two or three sentences a director can read in 20 seconds - customer impact, scope, current status.>>

## 2. Technical Forensic Evidence
- **Originating service:** <<FILL>>
- **Owning team / contact:** <<FILL>>
- **First error (UTC):** <<FILL>>
- **Source location:** <<FILL: path:line and Class.method>>

## 3. Root Cause Analysis
<<FILL: explain why the pool is exhausted. Mention that the failing line is where the thread WAITS, and where the connections actually leak.>>

## 4. Recommended Permanent Fix
<<FILL: describe the change and include a short java code block showing the corrected pattern>>
