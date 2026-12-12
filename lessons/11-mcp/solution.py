def request(req_id,method,params=None):
    out = {"jsonrpc":"2.0","id":req_id,"method":method}
    if params is not None: out["params"] = params
    return out

def result(response,req_id):
    if not isinstance(response,dict) or response.get("jsonrpc") != "2.0" or "id" not in response or type(response["id"]) != type(req_id) or response["id"] != req_id or "error" in response or "result" not in response:
        raise ValueError("invalid RPC response")
    return response["result"]
