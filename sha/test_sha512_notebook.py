"""Automated tests for sha512_interactive.ipynb.

Run:  python sha/test_sha512_notebook.py      (or: pytest sha/test_sha512_notebook.py)

The code cells are loaded straight from the notebook, so the tests always check the
code students actually run. A *test-only* compression function is defined here to
confirm end-to-end that the notebook's padding + message schedule produce the same
digest as hashlib.sha512() (hashlib is given the alphabet-mapped bytes). The notebook
itself runs only round 1 (t = 0) of Block 0, which is checked against this reference
and against NIST's published "abc" values (raw bytes 61 62 63 fed to the engine).
"""
import contextlib
import hashlib
import io
import json
import os
import random

NB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sha512_interactive.ipynb")


def load_cells(*tags, force_static=None):
    """Execute the notebook code cells carrying the given tags; return their namespace."""
    with open(NB_PATH, encoding="utf-8") as fh:
        nb = json.load(fh)
    ns = {"__name__": "sha512_nb"}
    for cell in nb["cells"]:
        if cell["cell_type"] == "code" and set(cell.get("metadata", {}).get("tags", [])) & set(tags):
            src = "".join(cell["source"])
            if force_static is not None:
                src = src.replace("FORCE_STATIC = False", f"FORCE_STATIC = {force_static}")
            with contextlib.redirect_stdout(io.StringIO()):
                exec(compile(src, f"<notebook:{cell['metadata']['tags'][0]}>", "exec"), ns)
    return ns


E = load_cells("engine")
MASK64 = E["MASK64"]


# ---------- test-only reference compression (NOT part of the notebook) ----------
def _icbrt(n):
    x = 1 << ((n.bit_length() + 2) // 3)
    while True:
        y = (2 * x + n // (x * x)) // 3
        if y >= x:
            break
        x = y
    while x ** 3 > n:
        x -= 1
    while (x + 1) ** 3 <= n:
        x += 1
    return x


def _primes(k):
    out, c = [], 2
    while len(out) < k:
        if all(c % p for p in out):
            out.append(c)
        c += 1
    return out


K_ROUND = [_icbrt(p << 192) & MASK64 for p in _primes(80)]   # frac(cbrt(p)) * 2^64


def _reference_round(H, Wt, Kt):
    """One textbook SHA-512 round (test-only, independent of the notebook's round1_steps)."""
    rotr, add = E["rotr64"], E["add64"]
    a, b_, c, d, e, f, g, h = H
    t1 = add(h, rotr(e, 14) ^ rotr(e, 18) ^ rotr(e, 41), (e & f) ^ (~e & MASK64 & g), Kt, Wt)
    t2 = add(rotr(a, 28) ^ rotr(a, 34) ^ rotr(a, 39), (a & b_) ^ (a & c) ^ (b_ & c))
    return [add(t1, t2), a, b_, c, add(d, t1), e, f, g]


def _digest_from_padded(padded):
    """Full SHA-512 using the notebook's blocks/words/schedule plus the test-only rounds."""
    rotr, add = E["rotr64"], E["add64"]
    H = list(E["H_INITIAL"])
    for block in E["split_blocks"](padded):
        W = E["message_schedule"](E["block_to_words"](block))
        a, b_, c, d, e, f, g, h = H
        for t in range(80):
            t1 = add(h, rotr(e, 14) ^ rotr(e, 18) ^ rotr(e, 41), (e & f) ^ (~e & MASK64 & g), K_ROUND[t], W[t])
            t2 = add(rotr(a, 28) ^ rotr(a, 34) ^ rotr(a, 39), (a & b_) ^ (a & c) ^ (b_ & c))
            h, g, f, e, d, c, b_, a = g, f, e, add(d, t1), c, b_, a, add(t1, t2)
        H = [add(x, y) for x, y in zip(H, (a, b_, c, d, e, f, g, h))]
    return "".join(E["hex64"](x) for x in H)


ALPHA_EXAMPLES = {
    "CSEJNU": [2, 18, 4, 9, 13, 20],
    "AHSANULHOQUEABIR": [0, 7, 18, 0, 13, 20, 11, 7, 14, 16, 20, 4, 0, 1, 8, 17],
    "JAGANNATHUNIVERSITY": [9, 0, 6, 0, 13, 13, 0, 19, 7, 20, 13, 8, 21, 4, 17, 18, 8, 19, 24],
}
LETTER_MESSAGES = ["", "A", "csejnu", "CSEJNU", "A" * 111, "A" * 112, "A" * 113, "Z" * 239, "Z" * 240,
                   "JAGANNATHUNIVERSITY" * 16, "AbCdEfGhIjKlMnOpQrStUvWxYz" * 20]


# ---------- tests ----------
def test_round_constant_sanity():
    assert K_ROUND[0] == 0x428a2f98d728ae22 and K_ROUND[79] == 0x6c44198c4a475817


def test_digest_matches_hashlib():
    # alphabet input: hashlib receives the mapped bytes (0..25), the notebook receives the letters
    for m, values in ALPHA_EXAMPLES.items():
        for variant, expected_bytes in ((m, values), (m.lower(), values), (m * 9, values * 9)):
            st = E["preprocess"](variant)
            assert list(st["data"]) == expected_bytes
            assert _digest_from_padded(st["padding"]["padded"]) == hashlib.sha512(bytes(expected_bytes)).hexdigest()
    for m in LETTER_MESSAGES:
        st = E["preprocess"](m)
        assert _digest_from_padded(st["padding"]["padded"]) == hashlib.sha512(st["data"]).hexdigest(), m
    # the padding/schedule engine itself on arbitrary byte strings (all 256 byte values)
    rng = random.Random(7)
    for n in (0, 1, 55, 111, 112, 113, 127, 128, 239, 240, 500):
        data = bytes(rng.randrange(256) for _ in range(n))
        assert _digest_from_padded(E["pad_message"](data)["padded"]) == hashlib.sha512(data).hexdigest(), n


def test_alphabet_mapping():
    assert E["ALPHABET_EXAMPLES"] == tuple(ALPHA_EXAMPLES)
    for word, values in ALPHA_EXAMPLES.items():
        data, rows = E["encode_input"](word)
        assert list(data) == values and len(rows) == len(word)
        assert [r["value"] for r in rows] == values
        assert E["encode_input"](word.lower())[0] == data                 # case-insensitive
        assert data != word.encode("ascii")                               # not ASCII
    upper = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    assert [E["alphabet_value"](c) for c in upper] == list(range(26))
    assert [E["alphabet_value"](c) for c in upper.lower()] == list(range(26))
    assert format(E["alphabet_value"]("Z"), "02x") == "19"
    assert E["preprocess"]("CSEJNU")["data"].hex() == "021204090d14"
    assert E["encode_input"]("")[0] == b""
    for bad in ("CSE JNU", "A1", "Ä", "আ", "ß", "-", "\n"):
        try:
            E["encode_input"](bad)
            raise AssertionError(f"{bad!r} should be rejected")
        except ValueError:
            pass
    import re
    src = open(NB_PATH, encoding="utf-8").read()
    assert not re.search(r"\bord\(", src), "the notebook must not use ord() / ASCII codes"


def test_round1_matches_reference():
    for m in ["CSEJNU", "AHSANULHOQUEABIR", "JAGANNATHUNIVERSITY", "", "A" * 112]:
        W = E["get_schedule"](E["preprocess"](m), 0)
        r = E["round1_steps"](W[0])
        assert list(r["after"].values()) == _reference_round(list(E["H_INITIAL"]), W[0], K_ROUND[0]), m
    # NIST "abc" example (raw bytes 61 62 63), intermediate values after t = 0
    p = E["pad_message"](b"abc")["padded"]
    r = E["round1_steps"](E["message_schedule"](E["block_to_words"](p))[0])
    assert E["hex64"](r["after"]["a"]) == "f6afceb8bcfcddf5" and E["hex64"](r["after"]["e"]) == "58cb02347ab51f91"
    assert E["K0"] == K_ROUND[0] and E["derive_round_constant"](2) == K_ROUND[0]


def test_padding_boundaries():
    expect = {0: (1, 895), 3: (1, 871), 111: (1, 7), 112: (2, 1023), 113: (2, 1015), 239: (2, 7), 240: (3, 1023)}
    for nbytes, (blocks, k) in expect.items():
        p = E["pad_message"](b"a" * nbytes)
        assert (p["n_blocks"], p["K"]) == (blocks, k), nbytes
        assert p["L"] + 1 + p["K"] + 128 == 1024 * p["n_blocks"]
        assert int.from_bytes(p["padded"][-16:], "big") == nbytes * 8
        assert E["bytes_to_bits"](p["padded"]) == E["pad_bitstring"](E["bytes_to_bits"](b"a" * nbytes))


def test_schedule_and_derivations():
    rng = random.Random(1)
    for m in LETTER_MESSAGES:
        st = E["preprocess"](m)
        for b in range(len(st["blocks"])):
            W = E["get_schedule"](st, b)
            assert len(W) == 80 and all(0 <= w <= MASK64 for w in W)
            for t in range(16, 80):
                d = E["derive_word"](W, t)
                assert d["result"] == W[t]
                assert d["s1"]["result"] == E["sigma1"](W[t - 2]) and d["s0"]["result"] == E["sigma0"](W[t - 15])
    for _ in range(500):
        x, n = rng.getrandbits(64), rng.randrange(1, 64)
        s = format(x, "064b")
        assert E["rotr64"](x, n) == int(s[-n:] + s[:-n], 2)
        assert E["shr64"](x, n) == int("0" * n + s[:-n], 2)


def test_constants():
    assert all(E["derive_initial_hash_value"](p) == h for p, h in zip(E["FIRST_8_PRIMES"], E["H_INITIAL"]))
    assert list(E["initialize_working_variables"]().values()) == list(E["H_INITIAL"])


def test_widget_interaction():
    try:
        import ipywidgets  # noqa: F401
    except ImportError:
        print("  (ipywidgets not installed — widget test skipped)")
        return
    ns = load_cells("engine", "render", "lab")
    lab = ns["LAB"]
    assert ns["HAS_WIDGETS"] and "C = 2" in lab.h_input.value and "Ready for 80 Compression Rounds" in lab.h_wv.value
    # type + Process
    lab.w_msg.value = "a" * 112          # lower-case letters, value 0
    assert "Input changed" in lab.w_status.value
    lab.w_process.click()
    assert len(lab.state["blocks"]) == 2 and "extra block" in lab.h_padding.value
    # no block selector anywhere; every module shows Block 0 (first block)
    assert not hasattr(lab, "w_blocks") and not hasattr(lab, "block")
    assert not any(isinstance(w, ipywidgets.Dropdown) and w.description == "Block"
                   for p in lab.panels.values() for w in getattr(p, "children", ()))
    for h in (lab.h_blocks, lab.h_words, lab.h_der, lab.h_table, lab.h_r1):
        assert "Block 0 (first block) of 2" in h.value
    W1 = ns["get_schedule"](lab.state, 0)
    assert ns["hex64"](W1[79]) in lab.h_table.value
    assert "Round 1 (t = 0)" in lab.h_r1.value and ns["hex64"](W1[0]) in lab.h_r1.value
    r1 = ns["round1_steps"](W1[0])
    assert ns["hex64"](r1["after"]["a"]) in lab.h_r1.value and ns["hex64"](r1["t1"]["result"]) in lab.h_r1.value
    lab.w_rstep.value = "ch"
    assert "Step 2 · Ch(e, f, g)" in lab.h_r1.value and "Step 3" not in lab.h_r1.value
    lab.w_rstep.value = "all"
    assert all(f"Step {i}" in lab.h_r1.value for i in range(1, 9))
    # word selection + steps
    lab.w_t.value = 79
    assert "derivation of W[79]" in lab.h_der.value and ns["hex64"](W1[79]) in lab.h_der.value
    lab.w_next.click(); assert lab.w_t.value == 79
    lab.w_prev.click(); assert lab.w_t.value == 78
    lab.w_step.value = "s0"
    assert "Step 2" in lab.h_der.value and "Step 1" not in lab.h_der.value
    lab.w_word.value = 15
    assert "W[15] (all 64 bits" in lab.h_words.value
    lab.nav["Go to length field"].click()
    assert lab.bit_start == lab.state["padding"]["sections"]["length"][0] // 64 * 64
    # example dropdown, invalid input, reset; there is no input-mode selector
    assert not hasattr(lab, "w_mode") and "mode" not in lab.state
    lab.w_example.value = 4
    assert lab.state["message"] == "csejnu" and lab.state["data"].hex() == "021204090d14"
    lab.w_msg.value = "CSE JNU"; lab.w_process.click()
    assert "not a letter" in lab.w_status.value and lab.state["message"] == "csejnu"
    lab.w_example.value = 3
    assert lab.state["data"] == bytes(ALPHA_EXAMPLES["JAGANNATHUNIVERSITY"])
    lab.w_reset.click()
    assert lab.state["message"] == "CSEJNU" and lab.w_t.value == 16 and lab.w_step.value == "all"
    assert lab.w_msg.value == "CSEJNU" and lab.w_rstep.value == "all"


def test_removed_sections_and_round_figure():
    nb = json.load(open(NB_PATH, encoding="utf-8"))
    text = json.dumps(nb)
    assert "Figure Check" not in text and "FIGURE_FINDINGS" not in text
    assert "## Validation" not in text and "## Fallback" not in text
    svg = load_cells("engine", "render")["ROUND_SVG"]
    for fix in ("ROTR14 ⊕ ROTR18 ⊕ ROTR41", "frac(∛2)", "σ0/σ1", "feed-forward"):
        assert fix in svg, fix


def test_static_fallback():
    ns = load_cells("engine", "render", "lab", force_static=True)
    assert not ns["HAS_WIDGETS"]
    ns["configure"](message="x" * 300, t=40, step="add", round_step="t2")
    assert "Block 0 (first block) of 3" in ns["LAB"].render("schedule") and "Step 3" in ns["LAB"].render("schedule")
    with contextlib.redirect_stdout(io.StringIO()) as out:
        ns["print_summary"](t=40)
    assert "Round 1 (t = 0)" in out.getvalue() and "Step 6 · T2" in ns["LAB"].render("round1")


if __name__ == "__main__":
    tests = [(k, v) for k, v in sorted(globals().items()) if k.startswith("test_") and callable(v)]
    for name, fn in tests:
        fn()
        print(f"PASS  {name}")
    print(f"\nAll {len(tests)} tests passed.")
