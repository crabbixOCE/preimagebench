import json


def transcript_text(path, include_summaries=False):
    """Render completed agent messages and optionally provider-visible summaries."""
    if path.is_dir():
        path = path / 'transcript.jsonl'

    blocks = []
    deltas = {}
    with path.open(encoding='utf-8') as file:
        for line in file:
            try:
                row = json.loads(line)
            except json.JSONDecodeError:
                continue
            if include_summaries and row.get('type') == 'codex_summary_delta':
                parts = deltas.setdefault(row['item_id'], {})
                parts.setdefault(row['summary_index'], []).append(row['delta'])
            if row.get('notification') != 'item/completed':
                continue

            item = row.get('item', {})
            if item.get('type') == 'agentMessage' and item.get('text', '').strip():
                blocks.append(item['text'].strip())
            elif include_summaries and item.get('type') == 'reasoning':
                parts = deltas.pop(item['id'], {})
                summary = item.get('summary') or [''.join(parts[index]) for index in sorted(parts)]
                text = '\n\n'.join(part.strip() for part in summary if part.strip())
                if text:
                    blocks.append(f'Reasoning summary\n{text}')

    if not blocks:
        return ''
    return '\n\n'.join(blocks) + '\n'
