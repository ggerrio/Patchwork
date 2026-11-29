from dataclasses import dataclass
from typing import Literal

import tree_sitter_python as tspython
from tree_sitter import Language, Node, Parser

_PY_LANGUAGE = Language(tspython.language())


@dataclass(frozen=True)
class CodeChunkItem:
    file_path: str
    symbol_name: str
    chunk_type: Literal["function", "class"]
    start_line: int
    end_line: int
    content: str


def _extract_definition(node: Node, source_bytes: bytes, file_path: str) -> CodeChunkItem | None:
    target = node
    if node.type == "decorated_definition":
        inner = node.child_by_field_name("definition") or next(
            (c for c in node.children if c.type in {"function_definition", "class_definition"}),
            None,
        )
        if inner is None:
            return None
        target = inner

    if target.type == "function_definition":
        chunk_type: Literal["function", "class"] = "function"
    elif target.type == "class_definition":
        chunk_type = "class"
    else:
        return None

    name_node = target.child_by_field_name("name")
    symbol_name = (
        source_bytes[name_node.start_byte : name_node.end_byte].decode("utf-8")
        if name_node is not None
        else "<anonymous>"
    )
    return CodeChunkItem(
        file_path=file_path,
        symbol_name=symbol_name,
        chunk_type=chunk_type,
        start_line=node.start_point[0] + 1,
        end_line=node.end_point[0] + 1,
        content=source_bytes[node.start_byte : node.end_byte].decode("utf-8"),
    )


def chunk_python_source(source: str, file_path: str = "<string>") -> list[CodeChunkItem]:
    if not source.strip():
        return []

    source_bytes = source.encode("utf-8")
    tree = Parser(_PY_LANGUAGE).parse(source_bytes)

    chunks: list[CodeChunkItem] = []
    for child in tree.root_node.children:
        if child.type in {"function_definition", "class_definition", "decorated_definition"}:
            item = _extract_definition(child, source_bytes, file_path)
            if item is not None:
                chunks.append(item)
    return chunks
