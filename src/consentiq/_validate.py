from __future__ import annotations

import re
import types
from functools import cache
from typing import Any, Literal, Union, get_args, get_origin, get_type_hints, is_typeddict

from .generated import models

__all__ = ["non_null_fields", "problem_in", "required_fields"]

_SNAKE = re.compile(r"(?<!^)(?=[A-Z])")
_PRIMITIVES: dict[type, tuple[type, ...]] = {str: (str,), bool: (bool,), int: (int,), float: (int, float)}


def _constant(model: type, suffix: str) -> tuple[str, ...]:
    return getattr(models, f"{_SNAKE.sub('_', model.__name__).upper()}_{suffix}")


def required_fields(model: type) -> tuple[str, ...]:
    """The generated ``<MODEL>_REQUIRED_FIELDS`` tuple for a generated model."""
    return _constant(model, "REQUIRED_FIELDS")


def non_null_fields(model: type) -> tuple[str, ...]:
    """The generated ``<MODEL>_NON_NULL_FIELDS`` tuple: the required keys that never hold null."""
    return _constant(model, "NON_NULL_FIELDS")


@cache
def _hints(model: type) -> dict[str, Any]:
    return get_type_hints(model)


def _fits(value: Any, annotation: Any, path: str) -> str | None:
    if annotation is Any:
        return None
    origin = get_origin(annotation)
    if origin in (Union, types.UnionType):
        options = get_args(annotation)
        if value is None:
            return None if type(None) in options else f"{path} is null"
        problems = [_fits(value, option, path) for option in options if option is not type(None)]
        return None if any(p is None for p in problems) else problems[0]
    if value is None:
        return f"{path} is null"
    if origin is Literal:
        return None
    if origin is list:
        if not isinstance(value, list):
            return f"{path} is not a list"
        (item,) = get_args(annotation) or (Any,)
        for i, element in enumerate(value):
            if problem := _fits(element, item, f"{path}[{i}]"):
                return problem
        return None
    if origin is dict:
        if not isinstance(value, dict):
            return f"{path} is not an object"
        args = get_args(annotation)
        item = args[1] if len(args) == 2 else Any
        for key, element in value.items():
            if problem := _fits(element, item, f"{path}.{key}"):
                return problem
        return None
    if is_typeddict(annotation):
        return problem_in(value, annotation, path)
    allowed = _PRIMITIVES.get(annotation)
    if allowed is not None:
        if isinstance(value, bool) and annotation is not bool:
            return f"{path} is not a {annotation.__name__}"
        return None if isinstance(value, allowed) else f"{path} is not a {annotation.__name__}"
    return None


def problem_in(value: Any, model: type, path: str = "answer") -> str | None:
    """Says where a decoded body does not fit a generated model, or None when it fits.

    Every required key must be present, at the top level and in each nested generated model, and a key in
    the generated non-null constant must not hold null. Keys the model does not name are allowed, so a
    newer server's additions never break an older SDK.
    """
    if not isinstance(value, dict):
        return f"{path} is not an object"
    missing = [name for name in required_fields(model) if name not in value]
    if missing:
        return f"{path} is missing {', '.join(missing)}"
    required, non_null = required_fields(model), non_null_fields(model)
    for name, annotation in _hints(model).items():
        if name not in value:
            continue
        if value[name] is None:
            if name in non_null:
                return f"{path}.{name} is null"
            # The constants cover required keys only; an optional key's annotation still says if null is allowed.
            if name in required:
                continue
        if problem := _fits(value[name], annotation, f"{path}.{name}"):
            return problem
    return None
