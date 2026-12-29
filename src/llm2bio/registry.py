"""Discover installed recipes without executing user-provided module names."""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass
import importlib
from importlib.resources import files
import json
import re

Payload = dict
Transform = Callable[[Payload], Payload]
Grade = Callable[[Payload, Payload], Payload]


@dataclass(frozen=True)
class Recipe:
    """Only prepare() runs before the reader receives a question."""

    prepare: Transform
    score: Grade
    baseline: Transform
    example: Callable[[], Payload]

    def dry_run(self) -> Payload:
        """Score a fixed synthetic answer and a baseline. Do not contact a model."""
        case = self.example()
        question = self.prepare(case["data"])
        reference = case["reference"]
        return {
            "kind": "synthetic example",
            "question": question,
            "example_score": self.score(reference, case["prediction"]),
            "baseline_score": self.score(reference, self.baseline(case["data"])),
        }


class Registry:
    """A registry may hold built-in tasks, project-specific tasks, or both."""

    def __init__(self) -> None:
        self._loaders: dict[str, Callable[[], Recipe]] = {}

    def register(self, key: str, factory: Callable[[], Recipe]) -> None:
        key = key.lower()
        if not re.fullmatch(r"[a-z][a-z0-9_-]*", key):
            raise ValueError("Invalid task name")
        if key in self._loaders:
            raise ValueError(f"Duplicate task name {key}")
        if not callable(factory):
            raise TypeError("A recipe factory must be callable")
        self._loaders[key] = factory

    def get(self, key: str) -> Recipe:
        try:
            load = self._loaders[key.lower()]
        except KeyError:
            raise ValueError(f"Unknown task {key}") from None
        return load()

    def __iter__(self):
        return iter(sorted(self._loaders))


def _load(name: str) -> Recipe:
    package = f"benchmarks.{name}"
    module = importlib.import_module(f"{package}.recipe")

    def example() -> Payload:
        fixture = files(package).joinpath("example.json")
        return json.loads(fixture.read_text(encoding="utf-8"))

    return Recipe(module.prepare, module.score, module.baseline, example)


def builtin_registry() -> Registry:
    registry = Registry()
    for path in files("benchmarks").iterdir():
        if re.fullmatch(r"t[0-9]{2,}", path.name) and path.joinpath("recipe.py").is_file():
            registry.register(path.name, lambda key=path.name: _load(key))
    return registry


tasks = builtin_registry()
