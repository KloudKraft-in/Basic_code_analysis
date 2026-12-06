# Escalation: <service> - <symptom> - since <time IST>

| Field | Value |
|---|---|
| Incident | <INC-number> |
| Severity | <P1 / P2 / P3> |
| Raised by | <your name>, <your team> |
| Escalated to | <team>, <Slack channel>, <on-call schedule> |
| Raised at (IST) | <YYYY-MM-DD HH:MM> |

## 1. Summary
<2-3 sentences: what is broken, for whom, since when, and what the evidence points to.>

## 2. Impact
<Numbers: requests/orders/users affected, error rate, business effect, is there a workaround?>

## 3. Timeline (IST)
| Time | Event | Source |
|---|---|---|
| <HH:MM:SS> | <event> | <log file / change record> |

## 4. Root Cause Evidence
<Root-cause exception and message, the request id of one example, and WHY this evidence points to the cause.>

## 5. Code Location
| Item | Value |
|---|---|
| Repository | <repo> @ <tag or commit> |
| File | <path/from/repo/root> |
| Class / module | <class or module> |
| Method / function | <method> |
| Line | <line number> |
| Introduced by | <commit id - message - author - date, or "not determined"> |

## 6. Supporting Logs
Attached files (relative to this document):
- <evidence/file.log> - <what it shows>

Key lines:
```
<2-6 log lines with timestamps and request ids>
```

## 7. Checked and Ruled Out
- <What you verified that is NOT the cause, with the evidence.>

## 8. Recommended Next Steps
1. <Immediate mitigation - who>
2. <Permanent fix - who>
3. <Prevention - who>

## 9. Classification
<code / configuration / environment / integration> - <one sentence why>
