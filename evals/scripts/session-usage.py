"""Token and tool usage for Claude Code session transcripts, split by skill phase.

Usage: python3 -I session-usage.py <session.jsonl>...

A phase starts at each Skill invocation (ship, work-on, local-qa, ...). Subagent
transcripts in <session>/subagents/*.jsonl are counted under the phase that spawned
them when they can be matched, else under "subagents (unmatched)".
"""
import glob
import json
import os
import sys
from collections import Counter, defaultdict


def usage_of(entry):
    msg = entry.get("message") or {}
    u = msg.get("usage") or {}
    return {
        "fresh_in": u.get("input_tokens", 0) + u.get("cache_creation_input_tokens", 0),
        "cached_in": u.get("cache_read_input_tokens", 0),
        "out": u.get("output_tokens", 0),
    }


def tool_uses(entry):
    msg = entry.get("message") or {}
    content = msg.get("content")
    if entry.get("type") != "assistant" or not isinstance(content, list):
        return []
    return [c for c in content if isinstance(c, dict) and c.get("type") == "tool_use"]


def read(path):
    with open(path) as f:
        for line in f:
            try:
                yield json.loads(line)
            except json.JSONDecodeError:
                continue


def subagent_totals(session_path):
    folder = os.path.splitext(session_path)[0]
    total = Counter()
    count = 0
    for sub in glob.glob(os.path.join(folder, "subagents", "*.jsonl")):
        count += 1
        seen = set()
        for e in read(sub):
            mid = (e.get("message") or {}).get("id")
            if e.get("type") == "assistant" and mid not in seen:
                seen.add(mid)
                total.update(usage_of(e))
    return count, total


def analyze(path):
    phases = defaultdict(Counter)
    tools = defaultdict(Counter)
    phase = "before skill"
    order = []
    seen = set()
    user_msgs = 0
    for e in read(path):
        if e.get("type") == "user" and isinstance((e.get("message") or {}).get("content"), str):
            user_msgs += 1
        for t in tool_uses(e):
            name = t.get("name", "")
            if name == "Skill":
                phase = (t.get("input") or {}).get("skill", "skill?")
                order.append(phase)
            tools[phase][name.split("__")[-1]] += 1
        mid = (e.get("message") or {}).get("id")
        if e.get("type") == "assistant" and mid not in seen:
            seen.add(mid)
            phases[phase].update(usage_of(e))
            phases[phase]["calls"] += 1
    sub_count, sub_total = subagent_totals(path)
    return order, phases, tools, user_msgs, sub_count, sub_total


def fmt(n):
    return f"{n / 1000:.0f}k"


def main():
    for path in sys.argv[1:]:
        order, phases, tools, user_msgs, sub_count, sub_total = analyze(path)
        main_total = sum((c for c in phases.values()), Counter())
        print(f"\n## {os.path.basename(path)}")
        print(f"skills: {' → '.join(order) or '-'} | user messages: {user_msgs} | subagents: {sub_count}")
        print(f"main: {main_total['calls']} calls, fresh in {fmt(main_total['fresh_in'])}, cached in {fmt(main_total['cached_in'])}, out {fmt(main_total['out'])}")
        print(f"subagents: fresh in {fmt(sub_total['fresh_in'])}, cached in {fmt(sub_total['cached_in'])}, out {fmt(sub_total['out'])}")
        for name, c in phases.items():
            top = ", ".join(f"{k} {v}" for k, v in tools[name].most_common(5))
            print(f"  {name}: {c['calls']} calls, fresh {fmt(c['fresh_in'])}, cached {fmt(c['cached_in'])}, out {fmt(c['out'])} | {top}")


if __name__ == "__main__":
    main()
