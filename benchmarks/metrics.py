"""Reads the CLI logs of one run: tokens, turns, failed commands, instruction files read, and audit flags."""
import json, pathlib, re

# Codex reports totals of the whole session at each resumed turn. Antigravity does too in its result event,
# so its tokens are added up from the steps instead, which also covers a stage that was cut.
CUMULATIVE = {'codex'}
INSTRUCTIONS = re.compile(r'(?:skills|\.specify)/[\w./-]+\.md')
SUSPECT = re.compile(r'(WebSearch|WebFetch|web_search|search_web|next-learn|/pristine|'
                     r'(?:curl|wget)\s+[^"]*https?://(?!127\.0\.0\.1|localhost))')

def lines(path):
    for line in path.read_text(errors='replace').splitlines():
        try:
            yield line, json.loads(line)
        except ValueError:
            continue

def stage(path, cli):
    """input excludes cache for the three CLIs; output includes reasoning."""
    tokens, turns, failed, read, flags, messages, steps = None, None, 0, set(), set(), {}, {}
    for raw, event in lines(path):
        item = event.get('item', {})
        called = (item.get('type') == 'command_execution' or event.get('type') == 'assistant'
                  or event.get('event') == 'step_update')
        if called:
            read.update(INSTRUCTIONS.findall(raw))
            flags.update(SUSPECT.findall(raw))
        if cli == 'codex':
            if item.get('type') == 'command_execution' and event.get('type') == 'item.completed':
                failed += bool(item.get('exit_code'))
            if event.get('type') == 'turn.completed':
                u = event['usage']
                tokens = {'input': u['input_tokens'] - u['cached_input_tokens'],
                          'cache': u['cached_input_tokens'], 'output': u['output_tokens']}
        elif cli == 'claude':
            if event.get('type') == 'assistant':
                messages[event['message']['id']] = event['message']['usage']
            if event.get('type') == 'user':
                content = event.get('message', {}).get('content', [])
                failed += sum(bool(c.get('is_error')) for c in content if isinstance(c, dict))
            if event.get('type') == 'result':
                turns = event.get('num_turns')
                messages = {'result': event['usage']}
        elif event.get('event') == 'step_update' and event['step_update'].get('usage'):
            steps[event['step_update']['step_index']] = event['step_update']['usage']
        elif event.get('event') == 'result':
            turns = event['result'].get('num_turns')  # cumulative over the resumed session
    if steps:
        add = lambda key: sum(u.get(key) or 0 for u in steps.values())
        tokens = {'input': add('input_tokens'), 'cache': add('cache_read_tokens'), 'output': add('output_tokens')}
    if messages:
        total = lambda key: sum(u.get(key) or 0 for u in messages.values())
        tokens = {'input': total('input_tokens') + total('cache_creation_input_tokens'),
                  'cache': total('cache_read_input_tokens'), 'output': total('output_tokens')}
    return {'tokens': tokens, 'turns': turns, 'failed_commands': None if cli == 'agy' else failed,
            'instruction_files': sorted(read), 'flags': sorted(flags)}

def session(path):
    """The Codex thread of a stage, or None."""
    return next((e.get('thread_id') for _, e in lines(path) if e.get('type') == 'thread.started'), None)

def run(out, cli):
    """Per-stage metrics in order; tokens stay None when the CLI left no total."""
    result, seen, thread = [], {'input': 0, 'cache': 0, 'output': 0}, None
    for path in sorted(out.glob('*.jsonl'), key=lambda p: int(p.name.split('-')[0])):
        data = stage(path, cli)
        data['stage'] = path.stem.split('-', 1)[1]
        if session(path) != thread:
            seen, thread = dict.fromkeys(seen, 0), session(path)
        if data['tokens'] and cli in CUMULATIVE:
            now = data['tokens']
            data['tokens'] = {k: now[k] - seen[k] for k in now}
            seen = now
        result.append(data)
    return result
