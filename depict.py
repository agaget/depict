#!/usr/bin/env python
"""Depict, script to get Record information in a supported format.

This module provides Records name, type, unit and description in:
- Markdown
- CSV format
"""

import csv
import enum
import logging
from pathlib import Path

import click
from py_tree_sitter_epics import epicsdb
from py_tree_sitter_epics.epicsdb import Record
from rich.logging import RichHandler
import rich.traceback


class Format(enum.Enum):
    CSV = enum.auto()
    MD = enum.auto()


def _get_fields(pv: Record, field_names: list[str]) -> list[str]:
    if not field_names:
        return []

    pv_fields = dict(pv.fields)
    return [pv_fields[field_name] for field_name in field_names]


def _dump_csv(output, pvs: list[Record], field_names: list[str]) -> None:
    writer = csv.writer(output, delimiter=";")
    writer.writerow(["Name", "Type", *field_names, "Description"])
    for pv in pvs:
        field_values = _get_fields(pv, field_names)
        writer.writerow(
            [
                pv.record_name,
                pv.record_type,
                *field_values,
                pv.description,
            ]
        )


def print_in_format(pv: Record, fields: list[str], format: Format) -> None:
    """Print and the selected fields, in the format defined in argument."""
    separator = "|"
    output_field = ""
    for field in fields:
        for pv_field, value in pv.fields:
            if field == pv_field:
                output_field += value
        output_field += separator
    output = (
        separator
        + " "
        + pv.record_name
        + separator
        + pv.record_type
        + separator
        + output_field
        + pv.description
        + separator
    )
    logging.info("Print the following Record: %s", output)
    return output


def depict_file(
    input,
    output,
    format: Format,
    fields: list[str],
) -> None:
    record_parser = epicsdb.DbParser()
    record_parser.parse(input.read())
    record_list = record_parser.build_records_list()

    if format == Format.CSV:
        _dump_csv(output, record_list, fields)
        return

    if format == Format.MD:
        logging.info("md format")
        if fields != []:
            fields_header = " | ".join(fields)
            fields_header_separator = ""
            for i in range(len(fields)):
                fields_header_separator = "".join([fields_header_separator, " :---|"])
            output_str = f"""| Name | Type | {fields_header} | Description |
| :--------------- | :---------| {fields_header_separator} :-----|
"""
        else:
            output_str = """| Name | Type | Description |
| :--------------- | :---------| :-----|
"""

        output.write(output_str)

    field_list = fields
    for record_obj in record_list:
        output_str = print_in_format(record_obj, field_list, format) + "\n"

        logging.info(output_str)
        output.write(output_str)

    # rewriting files but escaping dollar characters by preceeding them with backslash
    if format == "md":
        logging.info("Escaping $ in output file")
        # reading current content of output_file
        with Path.open(output_file) as file:
            output = file.read()
        output = output.replace("$", "\\$")
        # rewriting the file with modified content
        with Path.open(output_file, "w") as file:
            file.write(output)
    logging.info("Done")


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
    type=click.Choice(Format, case_sensitive=False),
    help="""Output format.
    For md, '$' in the output file are escaped by prefixing them with '\\'
    """,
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
# @click.argument("input", type=click.Path(exists=True, path_type=Path))
@click.argument("input", type=click.File("r"))
@click.argument("output", type=click.File("w"), default="-")
@click.version_option()
def depict(
    verbose: int,
    format: Format,
    recursive: bool,
    one_file: bool,
    field: list[str],
    input: Path,
    output,
):
    """DEPICT: Document EPICs daTabase.

    Serialize EPICS records from INPUT to a csv or markdown table file OUTPUT.
    INPUT must be an EPICS database file.

    If --recursive is specified, INPUT must be a directory instead.
    If --recursive is specified, but not --on-file, OUTPUT must be a directory.

    If OUTPUT isn't specified, output the content to the terminal.
    """
    rich.traceback.install()

    arg_debug = logging.WARNING - (verbose * 10)
    fields = field

    logging.basicConfig(
        level=arg_debug,
        handlers=[RichHandler(rich_tracebacks=True, show_time=False)],
    )

    # TODO: recursive and one-file ignored

    depict_file(input, output, format, fields)


if __name__ == "__main__":
    depict()
