#!/usr/bin/env python
"""Depict, script to get Record information in a supported format.

This module provides Records name, type, unit and description in:
- Markdown
- CSV format
"""

import argparse
import logging
import os
from pathlib import Path

from py_tree_sitter_epics import epicsdb
from py_tree_sitter_epics.epicsdb import Record


def print_in_format(pv: Record, fields: list[str], format_output: str) -> None:
    """Print and the selected fields, in the format defined in argument."""
    if format_output == "csv":
        separator = ";"
    elif format_output == "md":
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
    input_file: str,
    output_file: str,
    format: str,
    fields: list[str],
) -> None:
    with Path.open(input_file) as file:
        code = file.read()
    record_parser = epicsdb.DbParser()
    record_parser.parse(code)
    record_list = record_parser.build_records_list()

    # cleaning old output_file content
    Path.open(output_file, "w").close()

    # appending new lines to output_file
    with Path.open(output_file, "a") as file:
        if format == "md":
            logging.info("md format")
            if fields != []:
                fields_header = " | ".join(fields)
                fields_header_separator = ""
                for i in range(len(fields)):
                    fields_header_separator = "".join(
                        [fields_header_separator, " :---|"]
                    )
                output_str = f"""| Name | Type | {fields_header} | Description |
| :--------------- | :---------| {fields_header_separator} :-----|
"""
            else:
                output_str = """| Name | Type | Description |
| :--------------- | :---------| :-----|
"""

            file.write(output_str)

        field_list = fields
        for record_obj in record_list:
            output_str = print_in_format(record_obj, field_list, format) + "\n"

            logging.info(output_str)
            file.write(output_str)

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


def depict_folder(
    input_folder: str, output: str, format: str, fields: list[str], one_file: bool
) -> None:
    logging.info(
        "Print the *.template files of the following folder : %s", input_folder
    )
    if one_file:
        single_output_file = output
        output_folder = os.path.dirname(output)
        # cleaning old single_output_file content
        Path.open(single_output_file, "w").close()
    else:
        output_folder = output
        if not os.path.exists(output_folder):
            logging.info("Creating %s", output_folder)
            os.makedirs(output_folder)
    for filename in os.listdir(input_folder):
        # Check if the file has a .template or .db extension
        if filename.endswith((".template", ".db")):
            file_path = os.path.join(input_folder, filename)
            if filename.endswith(".template"):
                output_file = filename.replace(".template", f".{format}")
            if filename.endswith(".db"):
                output_file = filename.replace(".db", f".{format}")
            output_path = os.path.join(output_folder, output_file)
            logging.info("Using Depict on %s : output in %s", file_path, output_path)
            depict_file(file_path, output_path, format, fields)
            # if one-file argument has been specified, the output of the previous depict_file function (output_path), is now written into single_output_file
            if one_file:
                logging.info(
                    "Appending content of %s into %s", output_path, single_output_file
                )
                # reading current content of output_path
                with Path.open(output_path) as file:
                    db_doc = file.read()
                # appending file content to single_output_file
                input_file_name = os.path.basename(file_path)
                db_name = f"**{input_file_name}**"
                with Path.open(single_output_file, "a") as file:
                    logging.info(
                        "Writing db name %s into %s", db_name, single_output_file
                    )
                    file.write(db_name)
                    file.write(f"\n\n")
                    logging.info("Writing db doc into %s", single_output_file)
                    file.write(db_doc)
                    file.write(f"\n")
                # removing output_path
                logging.info("Removing %s", output_path)
                os.remove(output_path)


def main() -> None:
    """Program's main entry point."""
    #### Parser Argument declaration
    parser = argparse.ArgumentParser(
        prog="Depict",
        description="Document EPICs daTabase",
    )
    parser = argparse.ArgumentParser(
        description="Script to serialize EPICS records to csv file",
    )
    parser.add_argument(
        "input",
        help="Input file, EPICS format. This argument must be a folder if -r option is specified",
    )
    parser.add_argument(
        "output",
        help="Output file. This argument must be a folder if -r option is specified, but must be a file if -r and --one-file options are both specified",
    )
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
        "-f",
        "--format",
        choices=["csv", "md"],
        default="csv",
        help="Output format. csv or md. For md, '$' in the output file are escaped by preceeding them with '\\'",
    )

    parser.add_argument(
        "-r",
        "--recursive",
        action="store_true",
        help="Recursively use depict on all .template files found in the input folder. New files are created in the output folder and have the same name as the .template files but with .md or .csv extension, depending on the chosen format",
    )

    parser.add_argument(
        "--fields",
        nargs="*",
        type=str,
        default=[],
        help="list of record fields to be included. Needs to be placed AFTER positional arguments",
    )

    parser.add_argument(
        "--one-file",
        action="store_true",
        help="Used with --recursive option : output is a single file. When this option is specified, output argument must be a file.",
    )

    args = parser.parse_args()
    arg_input = args.input
    arg_output = args.output

    arg_debug = logging.WARNING if args.verbosity is None else args.verbosity * 10

    logging.basicConfig(level=arg_debug)

    try:
        if args.recursive:
            if not os.path.isdir(arg_input):
                raise NotADirectoryError(
                    "-r option specified : input directory not found or is not a directory"
                )
            if args.one_file:
                if os.path.isdir(arg_output):
                    raise FileNotFoundError(
                        "--one-file option specified : output must be a file"
                    )
            elif os.path.isfile(arg_output):
                raise NotADirectoryError(
                    "-r option specified without --one-file option : output must be a folder"
                )
            depict_folder(
                arg_input, arg_output, args.format, args.fields, args.one_file
            )
        else:
            if not os.path.isfile(arg_input):
                raise FileNotFoundError(
                    "-r option not specified : input file not found or is a directory"
                )
            if args.one_file:
                raise ValueError(
                    "--one-file option specified : this option can only be used with -r option"
                )
            depict_file(arg_input, arg_output, args.format, args.fields)

    except OSError:
        logging.exception("OSError")
    except epicsdb.DbParserError:
        logging.exception("Error while parsing EPICS database")
    finally:
        logging.info("Finish")


if __name__ == "__main__":
    main()
