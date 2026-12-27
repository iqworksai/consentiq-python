__all__ = ["JS_WHITESPACE_CLASS", "js_trim"]

# ECMAScript's WhiteSpace and LineTerminator, which String.prototype.trim and \s use. Python's own set
# differs: it includes NEL (U+0085) and the information separators (U+001C to U+001F), and leaves out
# the BOM (U+FEFF).
JS_WHITESPACE_CLASS = "\t\n\v\f\r \u00a0\u1680\u2000-\u200a\u2028\u2029\u202f\u205f\u3000\ufeff"
"""The set as the body of a regular-expression character class."""

_JS_TRIM_CHARS = (
    "\t\n\v\f\r \u00a0\u1680" + "".join(map(chr, range(0x2000, 0x200B))) + "\u2028\u2029\u202f\u205f\u3000\ufeff"
)


def js_trim(text: str) -> str:
    """Trims exactly what JavaScript's ``String.prototype.trim`` trims."""
    return text.strip(_JS_TRIM_CHARS)
