#!/usr/bin/env python
"""Depict, script to get Record information in a supported format.

This module provides Records name, type, unit and description in:
- Markdown
- CSV format
"""

import csv
import enum
import logging
import os
import re
from abc import ABCMeta, abstractmethod
from collections.abc import Generator
from contextlib import contextmanager
from pathlib import Path
from typing import Self, TextIO, cast

import click
import rich.box
import rich.traceback
from py_tree_sitter_epics import epicsdb
from py_tree_sitter_epics.epicsdb import Record
from rich.console import Console
from rich.logging import RichHandler
from rich.table import Table


class WriterBase(metaclass=ABCMeta):
    """Base class for writers."""

    @abstractmethod
    def __init__(self, output: TextIO, field_names: list[str]) -> None:
        """Initialize a writer for the given format."""

    def add_records_from_file(self, input: TextIO) -> None:
        """Add all records from the given DB or template file."""
        record_parser = epicsdb.DbParser()
        record_parser.parse(input.read())
        for record in record_parser.build_records_list():
            self.add_record(record)

    @abstractmethod
    def add_record(self, record: Record) -> None:
        """Add a given record to the output file."""

    @abstractmethod
    def finalize(self) -> None:
        """Finish writing to the output file."""


class CSVWriter(WriterBase):
    """Writer for the CSV format."""

    def __init__(self, output: TextIO, field_names: list[str]) -> None:
        self.field_names = field_names
        self.writer = csv.writer(output, delimiter=";")
        self.writer.writerow(["Name", "Type", *field_names, "Description"])

    def add_record(self, record: Record) -> None:
        self.writer.writerow(_record_row(record, self.field_names))

    def finalize(self) -> None:
        pass


def _escape_markdown(inp: str) -> str:
    r"""Escape \, $, | for markdown tables."""
    return re.sub(r"([\\$|])", r"\\\1", inp)


class MarkdownWriter(WriterBase):
    """Writer for the Markdown format."""

    def __init__(self, output: TextIO, field_names: list[str]) -> None:
        self.field_names = field_names
        self.console = Console(file=output, markup=False)
        self.table = Table(
            "Name",
            "Type",
            *field_names,
            "Description",
            box=rich.box.MARKDOWN,
        )

    def add_record(self, record: Record) -> None:
        self.table.add_row(
            *[_escape_markdown(inp) for inp in _record_row(record, self.field_names)],
        )

    def finalize(self) -> None:
        self.console.print(self.table)


class Format(enum.Enum):
    """Supported output formats for Depict."""

    CSV = enum.auto()
    MD = enum.auto()

    def extension(self) -> str:
        """Return the file extension that corresponds to the given format."""
        match self:
            case Format.CSV:
                return ".csv"
            case Format.MD:
                return ".md"

    @classmethod
    def names(cls) -> list[str]:
        """Return a list of support format, for command-line parsing."""
        return [format.lower() for format in cls.__members__]

    @classmethod
    def from_name(cls, name: str) -> Self:
        """Convert a format name to an enum value."""
        if name is None:
            return ""
        else:
            return cls[name.upper()]


@contextmanager
def _writer(format: Format, *args, **kwargs) -> Generator[WriterBase, None, None]:
    """Get a writer for the given format.

    To be used with Python's "with" expression.
    """
    match format:
        case Format.CSV:
            writer = CSVWriter(*args, **kwargs)
        case Format.MD:
            writer = MarkdownWriter(*args, **kwargs)
    yield writer
    writer.finalize()


def _record_row(record: Record, field_names: list[str]) -> list[str]:
    pv_fields_list = cast("list[tuple[str, str]]", record.fields)
    pv_fields: dict[str, str] = dict(pv_fields_list)
    field_values = [pv_fields.get(field_name, "") for field_name in field_names]
    return [
        record.record_name,
        record.record_type,
        *field_values,
        record.description,
    ]


def _find_db_files(root_dir: Path) -> Generator[tuple[Path, str], None, None]:
    for root, _, filenames in os.walk(root_dir):
        for filename in filenames:
            if filename.endswith((".template", ".db")):
                yield Path(root), filename


def _process_dir(
    input_path: Path,
    output_path: Path,
    format: Format,
    field_names: list[str],
    one_file: bool,
) -> None:
    input_option = click.Path(exists=True, file_okay=False, path_type=Path)

    if output_path == "-" and not one_file:
        msg = "OUTPUT directory must be given when --recursive and not --one-file."
        raise click.UsageError(msg)

    if one_file:
        output_option = click.File("w")

        with (
            input_option(input_path) as input_dir,
            output_option(output_path) as output,
        ):
            for file_dir, filename in _find_db_files(input_dir):
                file = file_dir / filename
                with (
                    file.open("r") as input,
                    _writer(format, output, field_names) as writer,
                ):
                    output.write(f"**{file}**\n")
                    writer.add_records_from_file(input)
    else:
        output_option = click.Path(
            exists=True,
            file_okay=False,
            allow_dash=False,
            dir_okay=True,
            writable=True,
            path_type=Path,
        )

        with (
            input_option(input_path) as input_dir,
            output_option(output_path) as output_dir,
        ):
            for file_dir, filename in _find_db_files(input_dir):
                (output_dir / file_dir).mkdir(parents=True, exist_ok=True)
                with (
                    (file_dir / filename).open("r") as input,
                    (output_dir / file_dir / filename)
                    .with_suffix(format.extension())
                    .open("w") as output,
                ):
                    _process_file(input, output, format, field_names)


def _process_file(
    input: TextIO,
    output: TextIO,
    format: Format,
    field_names: list[str],
) -> None:
    with _writer(format, output, field_names) as writer:
        writer.add_records_from_file(input)


@click.command()
@click.option(
    "-v",
    "--verbose",
    count=True,
    help="Increase verbosity, can be specified up to 5 times",
)
@click.option(
    "-f",
    "--format",
    type=click.Choice(Format.names(), case_sensitive=False),
    help="""Output format""",
    default="md",
)
@click.option(
    "-r",
    "--recursive",
    is_flag=True,
    help="""Recursively use depict on all .template files found in the input folder.

    New files are created in the output folder
    and have the same name as the .template files but with .md or .csv extension,
    depending on the chosen format.
    """,
)
@click.option(
    "--one-file",
    is_flag=True,
    help="""With --recursive, output is a single file.
    When this option is specified, OUTPUT must be a file.
    """,
)
@click.option(
    "--field",
    multiple=True,
    help="Record field to include. Can be specified several times.",
)
@click.argument("input")
@click.argument("output", default="-")
@click.version_option()
def depict(  # noqa: PLR0913
    verbose: int,
    format: str,
    recursive: bool,
    one_file: bool,
    field: list[str],
    input: Path,
    output: Path,
) -> None:
    """DEPICT: Document EPICs daTabase.

    Serialize EPICS records from INPUT to a csv or markdown table file OUTPUT.
    INPUT must be an EPICS database file.

    If --recursive is specified, INPUT must be a directory instead.
    If --recursive is specified, but not --one-file, OUTPUT must be a directory
    and must be specified.

    If OUTPUT isn't specified, output the content to the terminal.
    """
    rich.traceback.install()

    arg_debug = logging.WARNING - (verbose * 10)
    fields = field

    logging.basicConfig(
        level=arg_debug,
        handlers=[RichHandler(rich_tracebacks=True, show_time=False)],
    )

    if recursive:
        _process_dir(input, output, Format.from_name(format), fields, one_file)
        return

    with click.File("r")(input) as inp, click.File("w")(output) as out:
        _process_file(inp, out, Format.from_name(format), fields)


if __name__ == "__main__":
    depict()
