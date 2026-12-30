# Look up a fictional order with MCP

A customer can return a purchase up to 30 days after delivery. Use the [MCP Python SDK](https://github.com/modelcontextprotocol/python-sdk) to check two return requests and two inaccessible order IDs.

The [client](client.py) starts the [server](server.py) as a subprocess, discovers its single tool and calls it over standard input and output (stdio). Once installed, the demo runs offline without a model or credentials.

From the repository root, use Python 3.11 or newer in a separate virtual environment.

```sh
cd examples/mcp-order-lookup
python -m venv venv
. venv/bin/activate
python -m pip install -r requirements.txt
python client.py
```

The server returns the number of days since delivery. The client checks both the structured result and its text copy before applying the policy.

```text
R1001 14 days approve
R1002 45 days decline
R1003 unavailable
R9999 unavailable
```

The demo always runs as Alice. Bob owns R1003 and R9999 does not exist. Both produce the same response so Alice cannot tell whether another customer's order exists.

The server scopes each lookup to the caller. In a real service, derive that identity from an authenticated session. The MCP read-only hint describes the tool and grants no permissions.

## Try another client

Keep the virtual environment active. Use [MCP Inspector](https://github.com/modelcontextprotocol/inspector) to see the tool schema and call the server directly. These commands were tested with Node.js 24.22.3.

```sh
npx @modelcontextprotocol/inspector@2.21.0 --cli python server.py --method tools/list
npx @modelcontextprotocol/inspector@2.21.0 --cli python server.py --method tools/call \
  --tool-name lookup_order --tool-arg order_id=R1003
```

Change `R1003` to `R1001` and look for `days_since_delivery` in the response. The server exposes no tool for issuing a refund.
