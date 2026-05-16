#!/usr/bin/env python
"""Read-only Mass Effect Legendary Edition package inspection helpers.

This intentionally implements only the small subset needed for investigation:
package decompression, name/import/export tables, function bytecode slicing, and
coarse reference/string scans. It does not write to game or mod files.
"""

from __future__ import annotations

import argparse
import ctypes
import math
import struct
from pathlib import Path


DEFAULT_OODLE = Path(
    r"C:\Users\abhmu\Documents\ME3TweaksModManager\data\ExternalTools"
    r"\Legendary Explorer\runtimes\win-x64\native\oo2core_8_win64.dll"
)


def i32(data: bytes | bytearray, offset: int) -> int:
    return struct.unpack_from("<i", data, offset)[0]


def u64(data: bytes | bytearray, offset: int) -> int:
    return struct.unpack_from("<Q", data, offset)[0]


def f32(data: bytes | bytearray, offset: int) -> float:
    return struct.unpack_from("<f", data, offset)[0]


def read_unreal_string(data: bytes | bytearray, offset: int) -> tuple[str, int]:
    length = i32(data, offset)
    offset += 4
    if length < 0:
        byte_len = -length * 2
        raw = data[offset : offset + byte_len]
        offset += byte_len
        return raw.decode("utf-16le", errors="replace").rstrip("\x00"), offset

    raw = data[offset : offset + length]
    offset += length
    return raw.decode("utf-8", errors="replace").rstrip("\x00"), offset


class OodleDecompressor:
    def __init__(self, dll_path: Path = DEFAULT_OODLE) -> None:
        self.dll_path = dll_path
        self._lib = None

    @property
    def lib(self):
        if self._lib is None:
            if not self.dll_path.exists():
                raise FileNotFoundError(f"Oodle DLL not found: {self.dll_path}")
            self._lib = ctypes.cdll.LoadLibrary(str(self.dll_path))
            self._lib.OodleLZ_Decompress.restype = ctypes.c_int
        return self._lib

    def decompress_block(self, source: bytes, uncompressed_size: int) -> bytes:
        src = (ctypes.c_ubyte * len(source)).from_buffer_copy(source)
        dst = (ctypes.c_ubyte * uncompressed_size)()
        result = self.lib.OodleLZ_Decompress(
            src,
            len(source),
            dst,
            uncompressed_size,
            1,
            1,
            0,
            None,
            0,
            None,
            None,
            None,
            0,
            3,
        )
        if result != uncompressed_size:
            raise RuntimeError(
                f"Oodle returned {result}, expected {uncompressed_size}"
            )
        return bytes(dst)


def decompress_package(data: bytes, oodle: OodleDecompressor) -> bytes:
    chunk_count = i32(data, 0x79)
    if chunk_count == 0:
        return data

    chunks: list[tuple[int, int, int, int]] = []
    offset = 0x7D
    total_size = 0
    for _ in range(chunk_count):
        uncompressed_offset, uncompressed_size, compressed_offset, compressed_size = (
            struct.unpack_from("<IIII", data, offset)
        )
        offset += 16
        chunks.append(
            (
                uncompressed_offset,
                uncompressed_size,
                compressed_offset,
                compressed_size,
            )
        )
        total_size = max(total_size, uncompressed_offset + uncompressed_size)

    output = bytearray(total_size)
    first_chunk_offset = min(chunk[0] for chunk in chunks)
    output[:first_chunk_offset] = data[:first_chunk_offset]

    for uncompressed_offset, uncompressed_size, compressed_offset, _ in chunks:
        _, block_size, _, _ = struct.unpack_from("<IIII", data, compressed_offset)
        block_header_offset = compressed_offset + 16
        block_count = math.ceil(uncompressed_size / block_size)
        blocks: list[tuple[int, int]] = []
        for _ in range(block_count):
            compressed_block_size, uncompressed_block_size = struct.unpack_from(
                "<II", data, block_header_offset
            )
            block_header_offset += 8
            blocks.append((compressed_block_size, uncompressed_block_size))

        compressed_pos = block_header_offset
        uncompressed_pos = uncompressed_offset
        for compressed_block_size, uncompressed_block_size in blocks:
            block = data[compressed_pos : compressed_pos + compressed_block_size]
            output[
                uncompressed_pos : uncompressed_pos + uncompressed_block_size
            ] = oodle.decompress_block(block, uncompressed_block_size)
            compressed_pos += compressed_block_size
            uncompressed_pos += uncompressed_block_size

    struct.pack_into("<i", output, 0x79, 0)
    return bytes(output)


class Package:
    def __init__(self, path: Path, oodle_path: Path = DEFAULT_OODLE) -> None:
        self.path = path
        self.raw = path.read_bytes()
        self.data = decompress_package(self.raw, OodleDecompressor(oodle_path))

        self.name_count = i32(self.data, 0x19)
        self.name_offset = i32(self.data, 0x1D)
        self.export_count = i32(self.data, 0x21)
        self.export_offset = i32(self.data, 0x25)
        self.import_count = i32(self.data, 0x29)
        self.import_offset = i32(self.data, 0x2D)

        self.names: list[str] = []
        offset = self.name_offset
        for _ in range(self.name_count):
            value, offset = read_unreal_string(self.data, offset)
            self.names.append(value)

        self.imports: list[tuple[int, int, int, int, int, int, int]] = []
        offset = self.import_offset
        for _ in range(self.import_count):
            self.imports.append(struct.unpack_from("<iiiiiii", self.data, offset))
            offset += 28

        self.exports: list[dict[str, int]] = []
        offset = self.export_offset
        for export_index in range(1, self.export_count + 1):
            class_index, super_index, link, name_index, name_number, archetype = (
                struct.unpack_from("<iiiiii", self.data, offset)
            )
            table_offset = offset
            offset += 24
            flags = u64(self.data, offset)
            offset += 8
            data_size, data_offset, _, count, _ = struct.unpack_from(
                "<iiiii", self.data, offset
            )
            offset += 20
            offset += 16
            offset += 4 * count
            self.exports.append(
                {
                    "idx": export_index,
                    "class": class_index,
                    "super": super_index,
                    "link": link,
                    "name": name_index,
                    "name_number": name_number,
                    "archetype": archetype,
                    "flags": flags,
                    "size": data_size,
                    "offset": data_offset,
                    "count": count,
                    "table_offset": table_offset,
                    "table_size": offset - table_offset,
                }
            )

    def name(self, index: int) -> str:
        if 0 <= index < len(self.names):
            return self.names[index]
        return f"<name {index}>"

    def object_path(self, uindex: int) -> str:
        if uindex == 0:
            return "None"
        if uindex > 0:
            return self.export_path(uindex)
        return self.import_path(-uindex - 1)

    def import_path(self, import_index: int) -> str:
        _, _, _, _, link, object_name_index, _ = self.imports[import_index]
        object_name = self.name(object_name_index)
        if link:
            return f"{self.object_path(link)}.{object_name}"
        return object_name

    def export_path(self, export_uindex: int) -> str:
        export = self.exports[export_uindex - 1]
        object_name = self.name(export["name"])
        if export["link"]:
            return f"{self.object_path(export['link'])}.{object_name}"
        return object_name

    def export_data(self, export_uindex: int) -> bytes:
        export = self.exports[export_uindex - 1]
        offset = export["offset"]
        return self.data[offset : offset + export["size"]]

    def find_exports(self, needles: list[str]) -> list[int]:
        found: list[int] = []
        lowered = [needle.lower() for needle in needles]
        for export in self.exports:
            path = self.export_path(export["idx"])
            path_lower = path.lower()
            if all(needle in path_lower for needle in lowered):
                found.append(export["idx"])
        return found

    def find_export_suffix(self, suffix: str) -> int | None:
        lowered = suffix.lower()
        for export in self.exports:
            if self.export_path(export["idx"]).lower().endswith(lowered):
                return export["idx"]
        return None


def function_script(raw: bytes) -> tuple[bytes, bytes]:
    """Return bytecode body and trailing function metadata."""

    script_size = i32(raw, 28)
    script_start = 32
    script_end = script_start + script_size
    return raw[script_start:script_end], raw[script_end:]


def ascii_strings(data: bytes, min_length: int = 8) -> list[tuple[int, str]]:
    strings: list[tuple[int, str]] = []
    chars: list[str] = []
    start = 0
    for offset, value in enumerate(data):
        if 32 <= value < 127:
            if not chars:
                start = offset
            chars.append(chr(value))
        else:
            if len(chars) >= min_length:
                strings.append((start, "".join(chars)))
            chars = []
    if len(chars) >= min_length:
        strings.append((start, "".join(chars)))
    return strings


def reference_scan(
    package: Package, data: bytes, terms: list[str]
) -> list[tuple[int, int, str]]:
    lowered = [term.lower() for term in terms]
    hits: list[tuple[int, int, str]] = []
    for offset in range(max(0, len(data) - 3)):
        value = i32(data, offset)
        path = None
        if 0 < value <= package.export_count:
            path = package.export_path(value)
        elif value < 0 and -value <= package.import_count:
            path = package.import_path(-value - 1)
        if path and any(term in path.lower() for term in lowered):
            hits.append((offset, value, path))
    return hits


def name_scan(
    package: Package, data: bytes, terms: list[str]
) -> list[tuple[int, int, str]]:
    lowered = [term.lower() for term in terms]
    hits: list[tuple[int, int, str]] = []
    for offset in range(max(0, len(data) - 3)):
        value = i32(data, offset)
        if 0 <= value < package.name_count:
            name = package.name(value)
            if any(term in name.lower() for term in lowered):
                hits.append((offset, value, name))
    return hits


def instanced_name(name: str, number: int) -> str:
    if number > 0:
        return f"{name}_{number - 1}"
    return name


def read_name_ref(package: Package, data: bytes, offset: int) -> tuple[str, int]:
    name_index = i32(data, offset)
    number = i32(data, offset + 4)
    return instanced_name(package.name(name_index), number), offset + 8


def parse_numbered_bio2da(
    package: Package, export_uindex: int
) -> tuple[list[int], list[str], dict[tuple[int, int], str]]:
    raw = package.export_data(export_uindex)
    row_count = i32(raw, 28)
    rows = [i32(raw, 32 + (4 * i)) for i in range(row_count)]

    none_offset = 32 + (4 * row_count)
    if package.name(i32(raw, none_offset)) != "None":
        raise RuntimeError(
            f"Could not find property terminator at 0x{none_offset:x}; "
            "this helper only supports the observed Bio2DANumberedRows layout"
        )

    offset = none_offset + 8
    is_indexed = i32(raw, offset) == 0
    if is_indexed:
        offset += 4

    cell_count = i32(raw, offset)
    offset += 4
    cells_by_linear_index: dict[int, str] = {}
    for implicit_index in range(cell_count):
        if is_indexed:
            linear_index = i32(raw, offset)
            offset += 4
        else:
            linear_index = implicit_index

        cell_type = raw[offset]
        offset += 1
        if cell_type == 0:
            value = str(i32(raw, offset))
            offset += 4
        elif cell_type == 1:
            value, offset = read_name_ref(package, raw, offset)
        elif cell_type == 2:
            value = f"{f32(raw, offset):.6g}"
            offset += 4
        else:
            raise RuntimeError(
                f"Unknown Bio2DA cell type {cell_type} at 0x{offset - 1:x}"
            )
        cells_by_linear_index[linear_index] = value

    if not is_indexed:
        offset += 4

    column_count = i32(raw, offset)
    offset += 4
    columns: list[str] = []
    for _ in range(column_count):
        column_name, offset = read_name_ref(package, raw, offset)
        column_index = i32(raw, offset)
        offset += 4
        if column_index != len(columns):
            raise RuntimeError(
                f"Unexpected column index {column_index}; expected {len(columns)}"
            )
        columns.append(column_name)

    cells: dict[tuple[int, int], str] = {}
    for linear_index, value in cells_by_linear_index.items():
        row = linear_index // column_count
        column = linear_index % column_count
        cells[(row, column)] = value

    return rows, columns, cells


def command_exports(args: argparse.Namespace) -> None:
    package = Package(args.package, args.oodle)
    print(
        f"{package.path.name}: raw={len(package.raw)} decompressed={len(package.data)} "
        f"names={package.name_count} imports={package.import_count} "
        f"exports={package.export_count}"
    )
    for export_uindex in package.find_exports(args.term):
        export = package.exports[export_uindex - 1]
        class_path = package.object_path(export["class"])
        super_path = package.object_path(export["super"])
        print(
            f"E{export_uindex:05d} {package.export_path(export_uindex)} "
            f"class={class_path} super={super_path} size={export['size']}"
        )


def command_function(args: argparse.Namespace) -> None:
    package = Package(args.package, args.oodle)
    terms = args.scan or []
    for suffix in args.function:
        export_uindex = package.find_export_suffix(suffix)
        if not export_uindex:
            print(f"missing: {suffix}")
            continue
        export = package.exports[export_uindex - 1]
        raw = package.export_data(export_uindex)
        script, tail = function_script(raw)
        print(
            f"\nE{export_uindex:05d} {package.export_path(export_uindex)} "
            f"super={package.object_path(export['super'])} "
            f"raw={len(raw)} script={len(script)} tail={tail.hex(' ')}"
        )
        if args.hex:
            print(script[: args.hex].hex(" "))
        for offset, value in ascii_strings(script):
            print(f"string @{offset:04x}: {value}")
        if terms:
            for offset, value, path in reference_scan(package, script, terms):
                print(f"ref @{offset:04x}: {value:7d} {path}")


def command_scan_functions(args: argparse.Namespace) -> None:
    package = Package(args.package, args.oodle)
    function_class = "core.function"
    printed = 0

    for export in package.exports:
        class_path = package.object_path(export["class"]).lower()
        if class_path != function_class:
            continue

        export_uindex = export["idx"]
        raw = package.export_data(export_uindex)
        if len(raw) < 32:
            continue
        script, _ = function_script(raw)

        refs = reference_scan(package, script, args.term)
        strings = [
            (offset, value)
            for offset, value in ascii_strings(script, min_length=args.min_string)
            if any(term.lower() in value.lower() for term in args.term)
        ]
        if not refs and not strings:
            continue

        print(
            f"\nE{export_uindex:05d} {package.export_path(export_uindex)} "
            f"script={len(script)}"
        )
        for offset, value, path in refs:
            print(f"ref @{offset:04x}: {value:7d} {path}")
        for offset, value in strings:
            print(f"string @{offset:04x}: {value}")
        printed += 1

    if printed == 0:
        print("no matching function references or strings")


def command_export_data(args: argparse.Namespace) -> None:
    package = Package(args.package, args.oodle)
    for suffix in args.export:
        export_uindex = package.find_export_suffix(suffix)
        if not export_uindex:
            print(f"missing: {suffix}")
            continue
        export = package.exports[export_uindex - 1]
        raw = package.export_data(export_uindex)
        print(
            f"\nE{export_uindex:05d} {package.export_path(export_uindex)} "
            f"class={package.object_path(export['class'])} "
            f"super={package.object_path(export['super'])} raw={len(raw)}"
        )
        if args.hex:
            print(raw[: args.hex].hex(" "))
        if args.scan:
            for offset, value, path in reference_scan(package, raw, args.scan):
                print(f"ref @{offset:04x}: {value:7d} {path}")
            for offset, value, name in name_scan(package, raw, args.scan):
                print(f"name @{offset:04x}: {value:7d} {name}")
        for offset, value in ascii_strings(raw, min_length=args.min_string):
            if not args.scan or any(
                term.lower() in value.lower() for term in args.scan
            ):
                print(f"string @{offset:04x}: {value}")


def command_bio2da(args: argparse.Namespace) -> None:
    package = Package(args.package, args.oodle)
    export_uindex = package.find_export_suffix(args.table)
    if not export_uindex:
        print(f"missing: {args.table}")
        return

    rows, columns, cells = parse_numbered_bio2da(package, export_uindex)
    print(
        f"{package.export_path(export_uindex)} rows={len(rows)} "
        f"columns={len(columns)}"
    )
    if args.list_columns:
        for i, column in enumerate(columns):
            print(f"{i:03d}\t{column}")
        if not args.term and not args.row:
            return

    selected_columns: list[int] | None = None
    if args.columns:
        selected_columns = []
        lowered_columns = {column.lower(): i for i, column in enumerate(columns)}
        for column in args.columns:
            if column.lower() not in lowered_columns:
                raise RuntimeError(f"Unknown column: {column}")
            selected_columns.append(lowered_columns[column.lower()])

    row_terms = {str(row) for row in args.row}
    terms = [term.lower() for term in args.term]
    printed = 0

    for row_index, row_name in enumerate(rows):
        row_values = {
            columns[column_index]: value
            for (cell_row, column_index), value in cells.items()
            if cell_row == row_index
        }
        haystack = "\t".join([str(row_name), *row_values.keys(), *row_values.values()])
        matches_terms = not terms or any(term in haystack.lower() for term in terms)
        matches_row = not row_terms or str(row_name) in row_terms
        if not matches_terms or not matches_row:
            continue

        print(f"\nrow {row_name}")
        if selected_columns is None:
            for column_index, column in enumerate(columns):
                value = row_values.get(column)
                if value not in (None, ""):
                    print(f"{column}\t{value}")
        else:
            for column_index in selected_columns:
                column = columns[column_index]
                print(f"{column}\t{row_values.get(column, '')}")
        printed += 1
        if args.limit and printed >= args.limit:
            break

    if printed == 0 and (terms or row_terms):
        print("no matching rows")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--oodle",
        type=Path,
        default=DEFAULT_OODLE,
        help="Path to oo2core_8_win64.dll",
    )
    subparsers = parser.add_subparsers(required=True)

    exports = subparsers.add_parser("exports", help="List exports matching terms")
    exports.add_argument("package", type=Path)
    exports.add_argument("term", nargs="+")
    exports.set_defaults(func=command_exports)

    function = subparsers.add_parser("function", help="Inspect function exports")
    function.add_argument("package", type=Path)
    function.add_argument("function", nargs="+", help="Export path suffix")
    function.add_argument("--scan", nargs="*", help="Reference scan filter terms")
    function.add_argument(
        "--hex",
        type=int,
        default=0,
        help="Print this many script bytes from the start of each function",
    )
    function.set_defaults(func=command_function)

    scan_functions = subparsers.add_parser(
        "scan-functions",
        help="Scan every function export for matching object references or strings",
    )
    scan_functions.add_argument("package", type=Path)
    scan_functions.add_argument("term", nargs="+")
    scan_functions.add_argument(
        "--min-string",
        type=int,
        default=8,
        help="Minimum ASCII string length to report",
    )
    scan_functions.set_defaults(func=command_scan_functions)

    export_data = subparsers.add_parser(
        "export-data",
        help="Inspect raw export data for matching object references, names, or strings",
    )
    export_data.add_argument("package", type=Path)
    export_data.add_argument("export", nargs="+", help="Export path suffix")
    export_data.add_argument("--scan", nargs="*", help="Reference/name/string terms")
    export_data.add_argument("--hex", type=int, default=0)
    export_data.add_argument("--min-string", type=int, default=8)
    export_data.set_defaults(func=command_export_data)

    bio2da = subparsers.add_parser(
        "bio2da",
        help="Inspect Bio2DANumberedRows exports by table suffix and row terms",
    )
    bio2da.add_argument("package", type=Path)
    bio2da.add_argument("table", help="Export path suffix, such as Powers_Powers")
    bio2da.add_argument("term", nargs="*", help="Terms to match against rows")
    bio2da.add_argument("--row", nargs="*", type=int, default=[], help="Row IDs to print")
    bio2da.add_argument("--columns", nargs="*", help="Column names to print")
    bio2da.add_argument("--list-columns", action="store_true", help="List table columns")
    bio2da.add_argument("--limit", type=int, default=0, help="Maximum rows to print")
    bio2da.set_defaults(func=command_bio2da)

    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
