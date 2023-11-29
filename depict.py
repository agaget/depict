import PV
import argparse
import logging


#### Parser Argument declaration
parser = argparse.ArgumentParser(prog="Depict", description="Document EPICs daTabase")
parser = argparse.ArgumentParser(
    description="Script to serialize EPICS records to csv file"
)
parser.add_argument("inputFile", help="Input file, EPICS format")
parser.add_argument("outputFile", help="Output file, simple csv format")
parser.add_argument(
    "-v",
    "--verbosity",
    type=int,
    choices=[0, 1, 2, 3, 4, 5],
    help="decrease output verbosity. 5 (Critical), 4 (Error), 3 (Warning, default), 2 (Info), 1 (Debug)",
)
parser.add_argument(
    "-egu", action="store_true", help="include engineering unit of the record"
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


if args.verbosity == None:
    arg_debug = logging.WARNING
else:
    arg_debug = args.verbosity * 10

logging.basicConfig(level=arg_debug)

try:
    with open(args.inputFile, "r") as file:
        code = file.read()
    pvParser= PV.PVParser()
    pvParser.parse(code)
    pv_list = pvParser.builtPVsFromNode()

    my_file = open(arg_input)
    open(arg_output, "w").close()
    output_file = open(arg_output, "a")
    if args.format == "md":
        logging.info("md format")
        if args.egu:
            outputStr = "| Name  | Type| Unit | Description |\n| :--------------- |:---------------:|-----:| -----:|\n"
        else:
            outputStr = "| Name  | Type|  Description |\n :--------------- |:---------------:| -----:|\n"

        output_file.write(outputStr)

    fieldList = []
    if args.egu:
        fieldList.append("EGU")
    for pv_obj in pv_list:
        outputStr = pv_obj.printInfo(fieldList, args.format) + "\n"

        logging.info(outputStr)
        output_file.write(outputStr)
    print("Done")

except IOError as e:
    logging.error(e)
except PV.PVParserError as e:
    logging.error(e)
finally:
    logging.info("Finish")
