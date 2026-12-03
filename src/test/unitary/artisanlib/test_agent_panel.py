"""Tests for artisanlib/agent_panel.py: which addresses an agent may have, and the conversation with an
OpenAI-compatible endpoint (a stand-in served on this computer): tool calls, the key, redirects and errors."""

import json
import threading
from collections.abc import Iterator
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any, override

import pytest

from artisanlib.agent_panel import (API_URL, PROVIDERS, TOOL_PARAMS, AgentChat, AgentConfig, AgentError, error_text, host, http_problem,
    is_local, message_text, openai_tools, origin, post_json, url_problem)
from artisanlib.roast_tools import DESCRIPTIONS


class Signal:
    def __init__(self) -> None:
        self.emitted:list[Any] = []

    def emit(self, *args:Any) -> None:
        self.emitted.append(args[0] if args else None)


class Relay:
    def __init__(self) -> None:
        self.reply, self.status, self.failed, self.done = Signal(), Signal(), Signal(), Signal()


class Tools:
    """Stands in for RoastTools."""

    def __init__(self) -> None:
        self.notes:list[str] = []

    def live(self) -> dict[str, Any]:
        return {'state': 'recording', 'BT': 201.0}

    def list_tastings(self, roast:str, bean:str, method:str, limit:int) -> list[dict[str, Any]]:
        return [{'roast': roast, 'bean': bean, 'method': method, 'limit': limit}]

    def add_roast_note(self, text:str) -> str:
        self.notes.append(text)
        return 'note added'

    def bean_plan(self, bean:str) -> dict[str, Any]:
        return {'bean': bean or 'the bean on the roaster', 'plan': None}

    def add_lesson(self, text:str, bean:str) -> str:
        self.notes.append(f'lesson for {bean or "this bean"}: {text}')
        return 'lesson added'

    def list_reviews(self) -> list[str]:
        return ['162 Honduras']

    def get_review(self, name:str) -> dict[str, Any]:
        return {'name': name, 'text': 'what happened'}


class Endpoint(BaseHTTPRequestHandler):
    """Answers like an OpenAI-compatible server: a question gets two tool calls, their results get a text."""

    requests:list[dict[str, Any]] = []

    @override
    def log_message(self, format:str, *args:Any) -> None: # noqa: A002 # pylint: disable=redefined-builtin
        pass

    def answer(self, code:int, body:Any, headers:dict[str, str]|None = None) -> None:
        raw = body if isinstance(body, bytes) else json.dumps(body).encode()
        self.send_response(code)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Content-Length', str(len(raw)))
        for k, v in (headers or {}).items():
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(raw)

    def do_POST(self) -> None: # noqa: N802 # pylint: disable=invalid-name
        body = json.loads(self.rfile.read(int(self.headers.get('Content-Length', 0))) or b'{}')
        Endpoint.requests.append({'path': self.path, 'authorization': self.headers.get('Authorization'), 'body': body})
        if self.path.startswith('/moved/'):
            self.answer(302, {}, {'Location': f"http://{self.headers.get('Host')}/v1/chat/completions"})
        elif self.path.startswith('/denied/'):
            self.answer(401, {'error': {'message': 'Incorrect API key provided'}})
        elif self.path.startswith('/text/'):
            self.answer(200, b'<html>not an API</html>')
        elif any(m.get('role') == 'tool' for m in body['messages']):
            bt = json.loads(next(m['content'] for m in body['messages'] if m.get('role') == 'tool'))['BT']
            self.answer(200, {'choices': [{'finish_reason': 'stop', 'message': {'role': 'assistant', 'content': f'BT is {bt}.'}}]})
        else:
            self.answer(200, {'choices': [{'finish_reason': 'tool_calls', 'message': {'role': 'assistant', 'content': None, 'tool_calls': [
                {'id': 'call_a', 'type': 'function', 'function': {'name': 'get_live_roast', 'arguments': '{}'}},
                {'id': 'call_b', 'type': 'function', 'function': {'name': 'list_tastings', 'arguments': '{"limit": "5", "unknown": 1}'}}]}}]})


@pytest.fixture
def endpoint() -> Iterator[str]:
    Endpoint.requests = []
    server = ThreadingHTTPServer(('127.0.0.1', 0), Endpoint)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    yield f'http://127.0.0.1:{server.server_address[1]}'
    server.shutdown()
    server.server_close()


def chat_with(url:str, key:str = 'k-test') -> tuple[AgentChat, Relay, AgentConfig]:
    relay = Relay()
    config = AgentConfig('openai', url, 'some-model')
    return AgentChat(Tools(), relay, keys=lambda _: (key, 'test')), relay, config # type: ignore[arg-type]


def test_addresses() -> None:
    assert url_problem('https://api.example.com/v1') == ''
    assert url_problem('http://localhost:11434/v1') == ''
    assert url_problem('http://127.0.0.1:1234/v1') == ''
    assert url_problem('http://[::1]:1234/v1') == ''
    for bad in ('http://api.example.com/v1', 'api.example.com', 'ftp://example.com', 'file:///C:/x', '', 'https://',
            'https://user:secret@example.com/v1', 'https://example.com/v1?key=1', 'https://example.com/v1#x'):
        assert url_problem(bad), bad
    assert origin('https://API.Example.com:8443/v1/') == 'https://api.example.com:8443'
    assert host('https://api.example.com:8443/v1') == 'api.example.com'
    assert is_local('http://localhost:11434/v1')
    assert not is_local('https://localhost.example.com/v1')
    assert url_problem(API_URL) == ''
    assert all(url_problem(spec['url']) == '' for spec in PROVIDERS.values())


def test_tools_offered() -> None:
    tools = openai_tools()
    assert [t['function']['name'] for t in tools] == list(TOOL_PARAMS) == list(DESCRIPTIONS)
    assert all(t['type'] == 'function' and t['function']['parameters']['type'] == 'object' for t in tools)
    # read the roast, the history and the tastings, add a note or a tasting: nothing that moves the roaster
    assert not any(word in ' '.join(TOOL_PARAMS) for word in ('set_', 'write', 'fan', 'drum', 'heat', 'mark'))
    for _, properties, required in TOOL_PARAMS.values():
        assert set(required) <= set(properties)


def test_conversation_with_tool_calls(endpoint:str) -> None:
    chat, relay, config = chat_with(endpoint + '/v1')
    chat.run(config, 'How is it going?', 'medium')
    assert relay.failed.emitted == []
    assert relay.reply.emitted == ['BT is 201.0.']
    assert relay.done.emitted == [None]
    assert not chat.busy
    assert [m['role'] for m in chat.messages] == ['user', 'assistant', 'tool', 'tool', 'assistant']
    first, second = Endpoint.requests
    assert first['path'] == second['path'] == '/v1/chat/completions'
    assert first['authorization'] == second['authorization'] == 'Bearer k-test'
    assert first['body']['model'] == 'some-model'
    assert first['body']['messages'][0]['role'] == 'system'
    assert len(first['body']['tools']) == 12
    results = [m for m in second['body']['messages'] if m['role'] == 'tool']
    assert [m['tool_call_id'] for m in results] == ['call_a', 'call_b']
    # the arguments are taken by name and made the type the tool wants; one the tool does not have is left out
    assert json.loads(results[1]['content']) == [{'roast': '', 'bean': '', 'method': '', 'limit': 5}]
    # a follow-up carries the whole conversation
    chat.run(config, 'And now?', 'medium')
    assert [m['role'] for m in Endpoint.requests[2]['body']['messages']][:7] == ['system', 'user', 'assistant', 'tool', 'tool', 'assistant', 'user']
    # another agent starts a conversation of its own
    chat.run(AgentConfig('openai', endpoint + '/v1', 'other-model'), 'Hello', 'medium')
    assert [m['role'] for m in Endpoint.requests[3]['body']['messages']] == ['system', 'user']


def test_no_key_no_header(endpoint:str) -> None:
    chat, relay, config = chat_with(endpoint + '/v1', key='')
    chat.run(config, 'How is it going?', 'medium')
    assert relay.reply.emitted == ['BT is 201.0.']
    assert all(r['authorization'] is None for r in Endpoint.requests)


def test_redirect_is_not_followed(endpoint:str) -> None:
    chat, relay, config = chat_with(endpoint + '/moved')
    chat.run(config, 'How is it going?', 'medium')
    assert len(Endpoint.requests) == 1 # the key went to the address set, and nowhere after it
    assert relay.reply.emitted == []
    assert 'another address' in relay.failed.emitted[0]
    assert chat.messages == [] # the turn is not kept


def test_errors_are_worded_for_the_operator(endpoint:str) -> None:
    chat, relay, config = chat_with(endpoint + '/denied')
    chat.run(config, 'How is it going?', 'medium')
    assert relay.failed.emitted == ['The API key was not accepted. Tap “Agent settings” to change it.']
    assert chat.messages == []
    chat, relay, config = chat_with(endpoint + '/text')
    chat.run(config, 'How is it going?', 'medium')
    assert 'did not answer in JSON' in relay.failed.emitted[0]
    with pytest.raises(AgentError, match='No connection to 127.0.0.1'):
        post_json('http://127.0.0.1:9/v1/chat/completions', '', {}, timeout=2)
    assert http_problem(404, 'model not found').startswith('Not found')
    assert 'Rate limited' in http_problem(429, '')
    assert http_problem(500, 'boom') == 'Error 500 from the endpoint: boom'
    assert error_text(b'{"error": {"message": "  bad\\n request "}}') == 'bad request'
    assert error_text(b'{"error": "nope"}') == 'nope'
    assert error_text(b'plain text') == 'plain text'


def test_call_tool() -> None:
    chat, relay, _ = chat_with('http://127.0.0.1:9/v1')
    assert json.loads(chat.call_tool('get_live_roast', '')) == {'state': 'recording', 'BT': 201.0}
    assert relay.status.emitted == ['reading the live roast…']
    assert chat.call_tool('add_roast_note', {'text': 'first crack heard'}) == 'note added'
    assert json.loads(chat.call_tool('get_bean_plan', '{}')) == {'bean': 'the bean on the roaster', 'plan': None}
    assert chat.call_tool('add_lesson', '{"text": "Cut heat earlier."}') == 'lesson added'
    assert json.loads(chat.call_tool('list_reviews', None)) == ['162 Honduras']
    assert json.loads(chat.call_tool('get_review', '{"name": 162}')) == {'name': '162', 'text': 'what happened'}
    assert 'error' in json.loads(chat.call_tool('add_lesson', '{"bean": "B"}'))
    assert 'error' in json.loads(chat.call_tool('set_fan', '{"value": 120}'))
    assert 'error' in json.loads(chat.call_tool('add_roast_note', '{}'))
    assert 'error' in json.loads(chat.call_tool('add_roast_note', 'not json'))
    assert 'error' in json.loads(chat.call_tool('list_tastings', '[1, 2]'))
    assert 'error' in json.loads(chat.call_tool('list_tastings', '{"limit": "many"}'))


def test_message_text() -> None:
    assert message_text('hello') == 'hello'
    assert message_text(None) == ''
    assert message_text([{'type': 'text', 'text': 'a'}, {'type': 'image_url'}, {'type': 'text', 'text': 'b'}]) == 'ab'
