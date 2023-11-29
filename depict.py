#!/usr/bin/python
"""Depict, script to get PV information in a supported format.

This module provides PVs name, type, unit and description in:
- Markdown
- CSV format
"""
import argparse
import logging
from pathlib import Path

import PV

#### Parser Argument declaration
parser = argparse.ArgumentParser(prog="Depict", description="Document EPICs daTabase")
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
    with Path.open(args.inputFile) as file:
        code = file.read()
    PVParser = PV.PVParser()
    PVParser.parse(code)
    pv_list = PVParser.build_pvs_list()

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
    for pv_obj in pv_list:
        output_str = pv_obj.print_in_format(field_list, args.format) + "\n"

        logging.info(output_str)
        output_file.write(output_str)
    logging.info("Done")

except OSError:
    logging.exception()
except PV.PVParserError:
    logging.exception()
finally:
    logging.info("Finish")
