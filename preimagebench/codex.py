import json
import os
import subprocess
import tempfile
import time
from contextlib import suppress


class CodexError(RuntimeError):
    pass


class CodexModel:
    def __init__(self, name, effort, *, web_search='live', check_budget=None):
        self.name = name
        self.effort = effort
        self.web_search = web_search
        self.check_budget = check_budget

    def run(self, instructions, prompt, tools, call_tool, log):
        with tempfile.TemporaryDirectory(prefix='preimagebench-codex-') as cwd, tempfile.TemporaryFile() as stderr:
            command = ['codex', 'app-server', '--listen', 'stdio://',
                       '-c', 'forced_login_method="chatgpt"', '-c', 'mcp_servers={}',
                       '-c', 'plugins={}', '-c', f'web_search={json.dumps(self.web_search)}',
                       '-c', 'project_doc_max_bytes=0', '-c', 'agents.enabled=false',
                       '--enable', 'skip_host_skill_discovery']
            for feature in ('shell_tool', 'unified_exec', 'apps', 'hooks', 'memories',
                            'multi_agent', 'multi_agent_v2', 'view_image', 'browser_use',
                            'browser_use_external', 'computer_use', 'goals', 'sleep_tool'):
                command.extend(('--disable', feature))
            env = {key: value for key, value in os.environ.items()
                   if key not in ('OPENAI_API_KEY', 'CODEX_API_KEY', 'OPENAI_BASE_URL')}
            process = subprocess.Popen(command, cwd=cwd, env=env, stdin=subprocess.PIPE,
                                       stdout=subprocess.PIPE, stderr=stderr, text=True, encoding='utf-8')
            try:
                connection = Connection(process, stderr)
                return self.turn(connection, cwd, instructions, prompt, tools, call_tool, log)
            finally:
                process.terminate()
                try:
                    process.wait(timeout=3)
                except subprocess.TimeoutExpired:
                    process.kill()
                    process.wait()
                with suppress(BrokenPipeError):
                    process.stdin.close()
                process.stdout.close()

    def turn(self, connection, cwd, instructions, prompt, tools, call_tool, log):
        connection.request(1, 'initialize', {
            'clientInfo': {'name': 'preimagebench', 'version': '1'},
            'capabilities': {'experimentalApi': True},
        })
        connection.send({'method': 'initialized'})
        # The account route can fail transiently before any model thread exists.
        for attempt in range(3):
            try:
                account = connection.request(2, 'account/read', {'refreshToken': False}).get('account') or {}
                break
            except CodexError as error:
                if attempt == 2 or 'workspace routing discovery failed' not in str(error):
                    raise
                log('account_route_retry', attempt=attempt + 1)
                time.sleep(2 ** (attempt + 1))
        if account.get('type') != 'chatgpt':
            raise CodexError('Codex must be signed in with ChatGPT')

        if self.check_budget:
            limits = connection.request(5, 'account/rateLimits/read', {})
            self.check_budget(limits['rateLimits'])

        thread = connection.request(3, 'thread/start', {
            'model': self.name, 'modelProvider': 'openai', 'allowProviderModelFallback': False,
            'cwd': cwd, 'ephemeral': True, 'sandbox': 'read-only', 'approvalPolicy': 'never',
            'baseInstructions': instructions, 'dynamicTools': tools,
            'config': {'model_reasoning_effort': self.effort, 'model_reasoning_summary': 'auto'},
        })
        if thread.get('model') != self.name or thread.get('reasoningEffort') != self.effort:
            raise CodexError(f'Codex resolved {thread.get("model")} at {thread.get("reasoningEffort")}')
        thread_id = thread['thread']['id']
        log('codex_thread', thread_id=thread_id, model=thread['model'], effort=thread['reasoningEffort'], auth='chatgpt',
            instruction_source_count=len(thread.get('instructionSources') or []))
        connection.send({'id': 4, 'method': 'turn/start', 'params': {
            'threadId': thread_id, 'model': self.name, 'effort': self.effort,
            'input': [{'type': 'text', 'text': prompt, 'text_elements': []}],
        }})

        final_message = None
        while True:
            event = connection.read()
            method = event.get('method')
            params = event.get('params', {})
            # App-server can multiplex child-thread notifications on this stream.
            # A different thread's completion or tool request cannot finish this trial.
            if params.get('threadId') not in (None, thread_id):
                if method and 'id' in event:
                    connection.reject(event['id'])
                continue
            if event.get('id') == 4 and 'error' in event:
                raise CodexError(event['error']['message'])
            if method == 'item/tool/call':
                answer = call_tool(params['tool'], params['arguments'], params['callId'])
                connection.send({'id': event['id'], 'result': {
                    'success': 'error' not in answer,
                    'contentItems': [{'type': 'inputText', 'text': json.dumps(answer, ensure_ascii=True)}],
                }})
                if answer.get('matched'):
                    return final_message
            elif method == 'account/rateLimits/updated' and self.check_budget:
                limits = params['rateLimits']
                if limits.get('limitId') in (None, 'codex'):
                    self.check_budget(limits)
            elif method == 'model/rerouted':
                raise CodexError('Codex rerouted the requested model')
            elif method == 'item/agentMessage/delta':
                log('codex_message_delta', item_id=params['itemId'], delta=params['delta'])
            elif method == 'item/reasoning/summaryTextDelta':
                log('codex_summary_delta', item_id=params['itemId'],
                    summary_index=params['summaryIndex'], delta=params['delta'])
            elif method in ('item/started', 'item/completed'):
                item = params['item']
                if item['type'] == 'commandExecution':
                    log('unexpected_codex_command', notification=method, item_id=item['id'])
                    raise CodexError('Unexpected native shell command outside the benchmark sandbox')
                if item['type'] == 'reasoning':
                    item = {key: value for key, value in item.items() if key != 'content'}
                if item['type'] in ('agentMessage', 'reasoning', 'webSearch'):
                    log('codex_item', notification=method, item=item)
                if method == 'item/completed' and item['type'] == 'agentMessage':
                    final_message = item.get('text')
            elif method == 'thread/tokenUsage/updated':
                log('codex_usage', usage=params.get('tokenUsage'))
            elif method == 'turn/completed':
                turn = params['turn']
                log('codex_turn', status=turn['status'])
                if turn['status'] != 'completed':
                    error = turn.get('error') or {}
                    raise CodexError(error.get('message', f'Codex turn {turn["status"]}'))
                return final_message
            elif method and 'id' in event:
                connection.reject(event['id'])


class Connection:
    def __init__(self, process, stderr):
        self.process = process
        self.stderr = stderr

    def send(self, value):
        self.process.stdin.write(json.dumps(value, ensure_ascii=True) + '\n')
        self.process.stdin.flush()

    def read(self):
        line = self.process.stdout.readline()
        if not line:
            self.stderr.seek(0)
            detail = self.stderr.read(2000).decode('utf-8', errors='replace').strip()
            raise CodexError(f'Codex app-server closed its connection. {detail}'.strip())
        return json.loads(line)

    def reject(self, request_id):
        self.send({'id': request_id, 'error': {'code': -32601, 'message': 'Unavailable in this benchmark'}})

    def request(self, request_id, method, params):
        self.send({'id': request_id, 'method': method, 'params': params})
        while True:
            event = self.read()
            if event.get('id') == request_id:
                if 'error' in event:
                    raise CodexError(f'{method}: {event["error"]["message"]}')
                return event['result']
            if 'id' in event and 'method' in event:
                self.reject(event['id'])
