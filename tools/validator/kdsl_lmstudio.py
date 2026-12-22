"""LM Studio native v1 evaluation backend; independent requests, explicit reasoning."""
import json
import time
from urllib import error, request, parse

DEFAULT_ENDPOINT = "http://127.0.0.1:1234/api/v1/chat"

def endpoint_url(endpoint):
    url = parse.urlparse(endpoint)
    if (url.scheme not in ("http", "https") or url.hostname not in ("localhost", "127.0.0.1", "::1")
            or url.username or url.password or url.query or url.fragment or url.path != "/api/v1/chat"):
        raise ValueError("LM Studio native endpoint must be loopback /api/v1/chat")
    return url

def fetch_json(url, key, timeout, payload=None):
    headers = {"Content-Type": "application/json"}
    if key:
        headers["Authorization"] = "Bearer " + key
    data = None if payload is None else json.dumps(payload, ensure_ascii=False).encode("utf-8")
    req = request.Request(url, data=data, headers=headers)
    try:
        with request.urlopen(req, timeout=timeout) as response:
            return json.loads(response.read().decode("utf-8"))
    except error.HTTPError as exc:
        raise RuntimeError(f"LM Studio API returned HTTP {exc.code}; stopping") from exc

def preflight(model, key, endpoint, context_length, thinking, timeout):
    url = endpoint_url(endpoint)
    if type(context_length) is not int or context_length <= 0 or thinking not in ("on", "off"):
        raise ValueError("native API requires explicit context length and thinking on/off")
    data = fetch_json(url._replace(path="/api/v1/models").geturl(), key, timeout)
    matches = [(m, instance) for m in data.get("models", []) for instance in m.get("loaded_instances", [])
               if instance.get("id") == model]
    if len(matches) != 1:
        raise ValueError("load exactly one matching model instance before evaluation")
    m, instance = matches[0]
    cfg = instance.get("config") or {}
    if cfg.get("context_length") != context_length:
        raise ValueError(f"loaded context_length={cfg.get('context_length')}, expected {context_length}")
    allowed = (m.get("capabilities", {}).get("reasoning") or {}).get("allowed_options", [])
    if thinking not in allowed:
        raise ValueError("requested reasoning setting not advertised by loaded model")
    return {"key":m.get("key"),"instance_id":instance["id"],"engine":instance.get("engine"),
            "quantization":m.get("quantization"),"selected_variant":m.get("selected_variant"),
            "config":cfg,"reasoning_allowed":allowed}

def count(value):
    return value if type(value) is int and value >= 0 else None

def limit_diagnostic(row, config=None):
    """Length boundaries are inferred from reported usage; not provider stop codes."""
    if row.get("status") == "completed":
        return "not_limited"
    cfg = config or row.get("run_config") or {}
    ctx = cfg.get("context_length")
    cap = cfg.get("max_output_tokens")
    i, o = count(row.get("input_tokens")), count(row.get("output_tokens"))
    if i is None or o is None:
        return "unknown"
    context_hit = type(ctx) is int and ctx > 0 and i+o >= ctx
    output_hit = type(cap) is int and cap > 0 and o >= cap
    if context_hit and output_hit:
        return "suspected_both_limits"
    if context_hit:
        return "suspected_context_limit"
    if output_hit:
        return "suspected_output_limit"
    return "unknown"

def parse_native(result, model, context_length, max_output_tokens, thinking):
    if result.get("model_instance_id") != model:
        raise ValueError("native model instance mismatch")
    stats = result.get("stats") or {}
    i, o, r = (count(stats.get(k)) for k in ("input_tokens","total_output_tokens","reasoning_output_tokens"))
    if r is not None and (o is None or r > o):
        raise ValueError("inconsistent reasoning usage")
    items = result.get("output")
    if not isinstance(items, list) or any(not isinstance(x, dict) for x in items):
        raise ValueError("invalid native output")
    messages = [x.get("content") for x in items if x.get("type") == "message"]
    answer = "".join(messages) if all(isinstance(x,str) for x in messages) else None
    reasoning_item = any(x.get("type") == "reasoning" for x in items)
    unsupported = any(x.get("type") not in ("message","reasoning") for x in items)
    # Native v1 non-stream response documents no finish_reason. Never synthesize "stop".
    # Treat below-boundary nonempty message as inferred complete, not provider-confirmed.
    hit = i is None or o is None or i+o >= context_length or o >= max_output_tokens
    verified_off = thinking == "off" and r == 0 and not reasoning_item
    if thinking == "off" and not verified_off:
        status, basis = "incomplete", "thinking_off_unverified"
    elif hit or unsupported or not answer or not answer.strip() or result.get("error"):
        status, basis = "incomplete", "boundary_or_missing_message"
    elif result.get("finish_reason") not in (None,"stop"):
        status, basis = "incomplete", "provider_nonstop"
    else:
        status, basis = "completed", "provider_stop" if result.get("finish_reason") == "stop" else "inferred_nonempty_below_limits"
    row = {"status":status,"completion_basis":basis,"finish_reason":result.get("finish_reason"),
           "response":answer,"model":model,"input_tokens":i,"output_tokens":o,
           "reasoning_tokens":r,"non_reasoning_tokens":o-r if o is not None and r is not None else None,
           "thinking_requested":thinking,"thinking_off_verified":verified_off,
           "reasoning_item_present":reasoning_item,"time_to_first_token_seconds":stats.get("time_to_first_token_seconds"),
           "tokens_per_second":stats.get("tokens_per_second")}
    row["limit_diagnostic"] = limit_diagnostic(row,{"context_length":context_length,"max_output_tokens":max_output_tokens})
    return row

def call_model(model, system, user, key, *, endpoint=DEFAULT_ENDPOINT, thinking, context_length,
               max_output_tokens=8192, temperature=0, timeout=600):
    endpoint_url(endpoint)
    if thinking not in ("on","off") or type(context_length) is not int or context_length <= 0:
        raise ValueError("explicit thinking and context length required")
    payload = {"model":model,"system_prompt":system,"input":user,"reasoning":thinking,
               "context_length":context_length,"max_output_tokens":max_output_tokens,
               "temperature":temperature,"stream":False,"store":False}
    started = time.monotonic()
    result = fetch_json(endpoint,key,timeout,payload)
    row = parse_native(result,model,context_length,max_output_tokens,thinking)
    row["elapsed_seconds"] = round(time.monotonic()-started,3)
    return row
