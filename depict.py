#!/usr/bin/env python
"""Depict, script to get Record information in a supported format.

This module provides Records name, type, unit and description in:
- Markdown
- CSV format
"""
import argparse
import logging
from pathlib import Path

from py_tree_sitter_epics import epicsdb


def print_in_format(pv: "Record", fields: "tuple", format_output: "str") -> None:
    """Print and the selected fields, in the format defined in argument."""
    if format_output == "csv":
        separator = ";"
    elif format_output == "md":
        separator = "|"
    output_field = ""
    for field in fields:
        for pv_field, value in pv.fields:
            if field == pv_field:
                output_field += value.replace('"', "")
        output_field += separator
    output = (
        separator
        + pv.record_name.replace('"', "")
        + separator
        + pv.record_type
        + separator
        + output_field
        + pv.description
        + separator
    )
    logging.info("Print the following Record: %s", output)
    return output


def main() -> None:
    """Program's main entry point."""
    #### Parser Argument declaration
    parser = argparse.ArgumentParser(
        prog="Depict", description="Document EPICs daTabase"
    )
    parser = argparse.ArgumentParser(
        description="Script to serialize EPICS records to csv file",
    )
    parser.add_argument("inputFile", help="Input file, EPICS format")
    parser.add_argument("outputFile", help="Output file, simple csv format")
    parser.add_argument(
        "-v",
        "--verbosity",
        type=int,
        choices=[0, 1, 2, 3, 4, 5],
        help="""
    decrease output verbosity. 5 (Critical), 4 (Error), 3 (Warning, default), 2 (Info), 1 (Debug)
    """,  # noqa: E501
    )
    parser.add_argument(
        "-egu",
        action="store_true",
        help="include engineering unit of the record",
    )
    parser.add_argument(
        "-f",
        "--format",
        choices=["csv", "md"],
        default="csv",
        help="Output format. csv or md",
    )

    args = parser.parse_args()
    arg_input = args.inputFile
    arg_output = args.outputFile

    arg_debug = logging.WARNING if args.verbosity is None else args.verbosity * 10

    logging.basicConfig(level=arg_debug)

    try:
        with Path.open(arg_input) as file:
            code = file.read()
        record_parser = epicsdb.DbParser()
        record_parser.parse(code)
        record_list = record_parser.build_records_list()

        Path.open(arg_output, "w").close()
        output_file = Path.open(arg_output, "a")
        if args.format == "md":
            logging.info("md format")
            if args.egu:
                output_str = """
    | Name  | Type| Unit | Description |
    | :--------------- |:---------------:|-----:| -----:|
    """
            else:
                output_str = """
    | Name  | Type|  Description |
    | :--------------- |:---------------:| -----:|
    """

            output_file.write(output_str)

        field_list = []
        if args.egu:
            field_list.append("EGU")
        for record_obj in record_list:
            output_str = print_in_format(record_obj, field_list, args.format) + "\n"

            logging.info(output_str)
            output_file.write(output_str)
        logging.info("Done")

    except OSError:
        logging.exception()
    except epicsdb.DbParserError:
        logging.exception()
    finally:
        logging.info("Finish")


if __name__ == "__main__":
    main()
