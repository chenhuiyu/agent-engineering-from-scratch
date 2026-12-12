"""Parse the legacy Mermaid sources in docs/diagrams/mermaid/.

Subset actually used by the 261 files: flowcharts (graph/flowchart LR|TD|TB|RL)
with rect/round/diamond/circle/hexagon/subroutine/cylinder/parallelogram nodes,
chains split across lines, `-- "text" -->` and `-->|text|` edge labels,
`subgraph ID["label"] ... end` groups; and sequenceDiagrams with participants,
->>/-->> messages (incl. self-messages) and `Note over A,B:` notes.

Output per figure (JSON-able dict):
  flowchart: {kind, direction, nodes:[{id,label,shape,sub}], edges:[{a,b,label,style}],
              subgraphs:[{id,label,nodes:[ids]}]}
  sequence:  {kind, participants:[{id,label}], messages:[{a,b,label,reply,self}],
              notes:[{over:[ids],text}]}
"""
import re

FLOW_OPS = ("-.->", "-->", "---", "==>", "--")
SEQ_OPS = ("-->>", "->>", "--x", "--o", "->", "--)")
OPENERS = {
    "[[": ("subroutine", "]]"),
    "{{": ("hexagon", "}}"),
    "((": ("circle", "))"),
    "[(": ("cylinder", ")]"),
    "[/": ("parallelogram", "/]"),
    "[\\": ("parallelogram", "\\]"),
    "[": ("rect", "]"),
    "(": ("round", ")"),
    "{": ("diamond", "}"),
}


class ParseError(Exception):
    pass


def _tokenize(src):
    """Tokens: ('str', s) | ('id', s) | ('sym', s) | ('nl', None)."""
    toks = []
    i, n = 0, len(src)
    while i < n:
        c = src[i]
        if c in " \t\r":
            i += 1
            continue
        if c == "\n":
            toks.append(("nl", None))
            i += 1
            continue
        if src.startswith("%%", i):
            j = src.find("\n", i)
            i = n if j < 0 else j
            continue
        if c == '"':
            j = i + 1
            while j < n and src[j] != '"':
                j += 1
            if j >= n:
                raise ParseError("unterminated string")
            toks.append(("str", src[i + 1:j]))
            i = j + 1
            continue
        two = src[i:i + 2]
        three = src[i:i + 3]
        four = src[i:i + 4]
        if four in ("-.->", "-->>"):
            toks.append(("sym", four)); i += 4; continue
        if three in ("->>", "--x", "--o", "-->", "---", "==>"):
            toks.append(("sym", three)); i += 3; continue
        if two in ("->", "--", "[[", "]]", "{{", "}}",
                   "((", "))", "[(", ")]", "[/", "/]", "[\\", "\\]"):
            toks.append(("sym", two)); i += 2; continue
        if c in "[](){}|;:,<>":
            toks.append(("sym", c)); i += 1; continue
        m = re.match(r"[A-Za-z_][A-Za-z0-9_-]*", src[i:])
        if m:
            toks.append(("id", m.group(0))); i += len(m.group(0)); continue
        m = re.match(r"[0-9][A-Za-z0-9_.]*", src[i:])
        if m:
            toks.append(("id", m.group(0))); i += len(m.group(0)); continue
        # Catch-all: any other single char becomes a symbol token (label
        # punctuation such as = + * ^ & ' % ? ! # . / inside bare labels).
        toks.append(("sym", c)); i += 1; continue
    return toks


class _FlowParser:
    def __init__(self, toks):
        self.t = [x for x in toks if x[0] != "nl"]
        self.i = 0
        self.nodes = {}
        self.edges = []
        self.subgraphs = []
        self.subgraph_ids = set()
        self.subgraph_refs = set()
        self.sub_stack = []

    def peek(self):
        return self.t[self.i] if self.i < len(self.t) else (None, None)

    def next(self):
        tok = self.t[self.i]
        self.i += 1
        return tok

    def expect_sym(self, s):
        k, v = self.next()
        if (k, v) != ("sym", s):
            raise ParseError(f"expected {s!r}, got {(k, v)!r}")

    def parse_node(self):
        k, nid = self.next()
        if k != "id":
            raise ParseError(f"expected node id, got {(k, nid)!r}")
        if nid in self.subgraph_ids:
            # Endpoint is a subgraph group, not a drawable node.
            self.subgraph_refs.add(nid)
            return nid
        shape, label = "rect", nid
        k2, v2 = self.peek()
        if k2 == "sym" and v2 in OPENERS:
            shape, closer = OPENERS[v2]
            self.next()
            parts = []
            while True:
                k3, v3 = self.next()
                if (k3, v3) == ("sym", closer):
                    break
                if k3 in ("str", "id"):
                    parts.append(v3)
                elif k3 == "sym":
                    parts.append(v3)
                else:
                    raise ParseError(f"unexpected token {(k3, v3)!r} inside node {nid}")
            label = "".join(parts).strip()
            # Bare-word labels lost their spaces (tokenizer splits on them);
            # recover by re-joining word runs with single spaces when the raw
            # label had no quotes: the token stream cannot tell, so join with
            # a space between two word tokens and none around punctuation.
            label = self._respacing(parts)
        if nid not in self.nodes:
            self.nodes[nid] = {"id": nid, "label": label, "shape": shape,
                               "sub": self.sub_stack[-1] if self.sub_stack else None}
        elif self.nodes[nid]["label"] == nid and label != nid:
            self.nodes[nid]["label"] = label
            self.nodes[nid]["shape"] = shape
        return nid

    @staticmethod
    def _respacing(parts):
        out = ""
        for p in parts:
            if not out:
                out = p
            elif re.fullmatch(r"[A-Za-z0-9_]+", p) and re.search(r"[A-Za-z0-9_]$", out):
                out += " " + p
            elif re.fullmatch(r"[A-Za-z0-9_]+", p) and out.endswith(("(", "[", "{", " ", ":", "/", "-", ",")):
                out += p
            elif p in (",", ".", ":", ";", ")", "]", "}", "%", "?", "!"):
                out += p
            elif out.endswith(("(", " ")):
                out += p
            else:
                out += p
        return out.strip()

    def parse_edge_label(self):
        """After --> or --: optional |label| or \"label\" -->, returns label."""
        k, v = self.peek()
        if (k, v) == ("sym", "|"):
            self.next()
            parts = []
            while True:
                k2, v2 = self.next()
                if (k2, v2) == ("sym", "|"):
                    break
                parts.append(v2)
            return self._respacing(parts)
        return ""

    def parse_chain(self):
        first = self.parse_node()
        prev = first
        while True:
            k, v = self.peek()
            if k != "sym" or v not in FLOW_OPS:
                return
            op = self.next()[1]
            style = "dotted" if op == "-.->" else "solid"
            label = ""
            if op == "--":
                # -- "text" --> or -- Yes --> (bare words) form
                k2, v2 = self.peek()
                if k2 == "str":
                    label = self.next()[1]
                    k3, v3 = self.next()
                    if (k3, v3) != ("sym", "-->"):
                        raise ParseError(f"expected --> after -- label, got {(k3, v3)!r}")
                elif (k2, v2) == ("sym", "-->"):
                    label = ""
                else:
                    parts = []
                    while True:
                        k3, v3 = self.next()
                        if (k3, v3) == ("sym", "-->"):
                            break
                        parts.append(v3)
                    label = self._respacing(parts)
            else:
                label = self.parse_edge_label()
            target = self.parse_node()
            self.edges.append({"a": prev, "b": target, "label": label, "style": style})
            prev = target

    def parse_block(self):
        while self.i < len(self.t):
            k, v = self.peek()
            if k == "id" and v == "subgraph":
                self.next()
                k2, v2 = self.peek()
                if k2 == "id":
                    sid = self.next()[1]
                    label = sid
                    k3, v3 = self.peek()
                    if k3 == "sym" and v3 in OPENERS:
                        shape, closer = OPENERS[v3]
                        self.next()
                        parts = []
                        while True:
                            k4, v4 = self.next()
                            if (k4, v4) == ("sym", closer):
                                break
                            parts.append(v4)
                        label = self._respacing(parts)
                    self.subgraphs.append({"id": sid, "label": label, "nodes": []})
                    self.subgraph_ids.add(sid)
                    self.sub_stack.append(sid)
                    self.parse_block()
                    self.sub_stack.pop()
                else:
                    raise ParseError("subgraph without id")
            elif k == "id" and v == "end":
                self.next()
                return
            elif k == "id" and v in ("direction", "classDef", "class", "style", "linkStyle", "click"):
                # Skip rest of this directive statement (to next chain start
                # is ambiguous; these do not occur in the corpus except as
                # label words, so reaching here is an error).
                raise ParseError(f"unsupported directive {v!r}")
            elif k == "sym" and v == ";":
                self.next()
            else:
                self.parse_chain()
        return


def parse_flowchart(src):
    toks = _tokenize(src)
    first = [t for t in toks if t[0] != "nl"]
    if not first or first[0] != ("id", "graph") and first[0] != ("id", "flowchart"):
        raise ParseError("not a flowchart")
    direction = "TD"
    if len(first) > 1 and first[1][0] == "id" and first[1][1] in ("LR", "TD", "TB", "RL", "BT"):
        direction = first[1][1]
    p = _FlowParser(toks)
    # Skip header tokens: graph/flowchart + direction.
    p.i = 2 if direction != "TD" or (len(first) > 1 and first[1][1] in ("LR", "TD", "TB", "RL", "BT")) else 1
    if len(first) > 1 and first[1][1] in ("LR", "TD", "TB", "RL", "BT"):
        p.i = 2
    else:
        p.i = 1
    p.parse_block()
    for sg in p.subgraphs:
        sg["nodes"] = [n["id"] for n in p.nodes.values() if n["sub"] == sg["id"]]
    nodes = list(p.nodes.values())
    edges = [{**e, "aSub": e["a"] in p.subgraph_ids,
              "bSub": e["b"] in p.subgraph_ids} for e in p.edges]
    return {"kind": "flowchart", "direction": direction, "nodes": nodes,
            "edges": edges, "subgraphs": p.subgraphs}


def parse_sequence(src):
    participants, messages, notes, rows = [], [], [], []
    seen = set()
    for raw in src.splitlines():
        line = raw.strip()
        if not line or line.startswith("%%") or line == "sequenceDiagram":
            continue
        m = re.match(r"participant\s+(\S+)(?:\s+as\s+(.+))?$", line)
        if m:
            pid, label = m.group(1), (m.group(2) or m.group(1)).strip()
            if pid not in seen:
                seen.add(pid)
                participants.append({"id": pid, "label": label})
            continue
        m = re.match(r"Note\s+(right of|left of|over)\s+([^:]+):\s*(.+)$", line)
        if m:
            place, who, text = m.group(1), m.group(2), m.group(3)
            over = [w.strip() for w in who.split(",")]
            note = {"place": place, "over": over, "text": text.strip()}
            notes.append(note)
            rows.append({"t": "note", "n": note})
            continue
        m = re.match(r"(\S+?)\s*(-->>|->>|--x|--o|->)\s*(\S+?)\s*:\s*(.+)$", line)
        if m:
            a, op, b, text = m.groups()
            msg = {"a": a, "b": b, "label": text.strip(),
                   "reply": op.startswith("--"), "self": a == b}
            messages.append(msg)
            rows.append({"t": "msg", "m": msg})
            continue
        raise ParseError(f"unparsed sequence line: {line!r}")
    return {"kind": "sequence", "participants": participants,
            "messages": messages, "notes": notes, "rows": rows}


def parse_mmd(src):
    head = src.strip().split(None, 1)[0]
    if head == "sequenceDiagram":
        return parse_sequence(src)
    if head in ("graph", "flowchart"):
        return parse_flowchart(src)
    raise ParseError(f"unknown diagram kind {head!r}")
