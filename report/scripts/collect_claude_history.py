"""Read only dated human/assistant text from Claude Code project transcripts."""
import json
import shlex
import subprocess
from pathlib import Path


def read_claude_file(path, source, start_at, end_at, records=None):
    from collect_work_history import Session, Message, parse_timestamp, message_text, clean_text
    if records is None:
        try:
            records = path.read_text(encoding="utf-8", errors="replace").splitlines()
        except OSError:
            return None
    label = f"Claude Code·{source}"
    session = Session(session_id=f"claude:{path.stem}", path=path, source="claude",
                      source_path=str(path), source_labels=[label],
                      evidence_paths=[str(path) if source == "本地" else f"{source}:{path}"])
    seen = set()
    for record in records:
        try:
            item = json.loads(record) if isinstance(record, str) else record
        except (ValueError, TypeError):
            continue
        if not isinstance(item, dict) or item.get("type") not in {"user", "assistant"}:
            continue
        message = item.get("message")
        if not isinstance(message, dict):
            continue
        timestamp = parse_timestamp(item.get("timestamp"))
        if timestamp is None or not start_at <= timestamp <= end_at:
            continue
        # Compacted summaries repeat past work; preserve their existence as context,
        # never classify their copied assertions as a new completion.
        content = message.get("content")
        text = clean_text(content) if isinstance(content, str) else message_text(content)
        if not text:
            continue
        role = item["type"]
        phase = "claude_context" if item.get("isCompactSummary") or item.get("isMeta") else "claude_progress"
        if role == "user" and phase != "claude_context":
            phase = "claude_request"
        if role == "assistant" and message.get("stop_reason") == "end_turn":
            phase = "final_answer"
        if role == "user" and text.startswith("<task-notification>"):
            phase = "claude_event"
        model = message.get("model") if role == "assistant" else ""
        model = model if isinstance(model, str) and model != "<synthetic>" else ""
        key = (item.get("uuid") or timestamp.isoformat(), role, text)
        if key in seen:
            continue
        seen.add(key)
        session.cwd = str(item.get("cwd") or session.cwd)
        sid = str(item.get("sessionId") or path.stem)
        # Subagents share sessionId with the root but have distinct branches.
        branch = f":{path.stem}" if "subagents" in path.parts else ""
        session.session_id = f"claude:{sid}{branch}"
        if model and model not in session.models:
            session.models.append(model)
        session.messages.append(Message(timestamp.astimezone(start_at.tzinfo), role, phase, text, model, label))
    if not session.messages:
        return None
    session.title = f"Claude Code · {session.cwd or path.parent.name} · {path.stem}"
    session.messages.sort(key=lambda m: m.timestamp)
    return session


# Remote output is allowlisted: never transport tool payloads, thinking blocks,
# request logs, settings, credentials, file snapshots, or shell history.
REMOTE_SCRIPT = r'''import json, os, sys, datetime
p=json.load(sys.stdin)
a=datetime.datetime.fromisoformat(p["start"]); b=datetime.datetime.fromisoformat(p["end"])
for raw in p["roots"]:
 root=os.path.expanduser(raw)
 if not os.path.isdir(root):
  print(json.dumps({"warning":"Claude Code root unavailable: "+raw})); continue
 for directory, _, names in os.walk(root):
  for name in names:
   if not name.endswith(".jsonl"): continue
   path=os.path.join(directory,name); records=[]
   try:
    with open(path,encoding="utf-8",errors="replace") as f:
     for line in f:
      try:
       d=json.loads(line)
       if not isinstance(d,dict) or d.get("type") not in ("user","assistant"): continue
       t=datetime.datetime.fromisoformat(d.get("timestamp","").replace("Z","+00:00"))
       if t.tzinfo is None: t=t.replace(tzinfo=datetime.timezone.utc)
       if not a<=t<=b: continue
       m=d.get("message",{})
       if not isinstance(m,dict): continue
       c=m.get("content")
       if isinstance(c,list): c=[{"type":"text","text":x["text"]} for x in c if isinstance(x,dict) and x.get("type")=="text" and isinstance(x.get("text"),str)]
       if not isinstance(c,(str,list)) or not c: continue
       r={k:d[k] for k in ("type","timestamp","sessionId","cwd","uuid","isCompactSummary","isMeta") if k in d}
       r["message"]={"content":c,"model":m.get("model"),"stop_reason":m.get("stop_reason")}
       records.append(r)
      except (ValueError,TypeError,KeyError): continue
   except OSError:
    print(json.dumps({"warning":"Claude Code transcript unreadable: "+path})); continue
   if records: print(json.dumps({"path":path,"records":records},ensure_ascii=False))
'''


def collect_remote_claude(hosts, config_path, roots, start_at, end_at):
    sessions, warnings = [], []
    payload = json.dumps({"roots": roots, "start": start_at.isoformat(), "end": end_at.isoformat()})
    for host in hosts:
        cmd = ["ssh", "-F", str(config_path), "-o", "BatchMode=yes", "-o", "ConnectTimeout=6",
               "-o", "ClearAllForwardings=yes", host, "python3 -c " + shlex.quote(REMOTE_SCRIPT)]
        try:
            result = subprocess.run(cmd, input=payload, text=True, capture_output=True, timeout=60)
        except (OSError, subprocess.TimeoutExpired):
            warnings.append(f"{host}: Claude Code SSH scan unavailable or timed out")
            continue
        if result.returncode:
            warnings.append(f"{host}: Claude Code SSH scan failed (exit {result.returncode})")
            continue
        for line in result.stdout.splitlines():
            try:
                item = json.loads(line)
            except ValueError:
                continue
            if "warning" in item:
                warnings.append(f"{host}: {item['warning']}")
            elif "path" in item:
                session = read_claude_file(Path(item["path"]), host, start_at, end_at, item["records"])
                if session:
                    sessions.append(session)
    return sessions, warnings
