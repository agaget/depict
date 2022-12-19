import re
import sys
import logging
import argparse


class PV:

    def __init__(self, name, type, description=""):
        self.name = name
        self.type = type
        self.description = description

    def print(self):
        logging.info("Find the following PV: " + self.name + ";" + self.type +
                     ";" + self.description)
        return self.name + ";" + self.type + ";" + self.description


parser = argparse.ArgumentParser(prog='Depict',
                                 description='Document EPICs daTabase')
parser = argparse.ArgumentParser(
    description='Script to serialize EPICS records to csv file')
parser.add_argument('inputFile', help='Input file, EPICS format')
parser.add_argument('outputFile', help='Output file, simple csv format')
parser.add_argument("-v",
                    "--verbosity",
                    type=int,
                    choices=[0, 1, 2, 3, 4, 5],
                    help="decrease output verbosity. 5 (Critical), 4 (Error), 3 (Warning, default), 2 (Info), 1 (Debug)")

args = parser.parse_args()
arg_input = args.inputFile
arg_output = args.outputFile
if (args.verbosity == None):
    arg_debug = logging.WARNING
else:
    arg_debug = args.verbosity * 10

logging.basicConfig(level=arg_debug)
isComment = False
commentMatch = "#.*"
description = ""
try:
    my_file = open(arg_input)
    open(arg_output, "w").close()
    output_file = open(arg_output, "a")
    for line in my_file:
        #Description
        m = re.search(r"#+(?P<desc>.*)", line)
        if m is not None:
            logging.debug(line + " is a comment!")
            description = m.group('desc')
            isComment = True
        else:
            #Record
            m = re.search(
                r"record(\s)*\((\s)*(?P<type>[a-zA-Z]+)(\s)*,(\s)*\"(?P<name>[a-zA-Z0-9(){}$_:-]+)\"",
                line)
            if m is not None:
                logging.debug(line + " is a record.")
                pv = PV(m.group('name'), m.group('type'), description)
                outputStr = pv.print() + "\n"
                output_file.write(outputStr)

            isComment = False
            description = ""

except IOError:
    my_file.close()
    output_file.close()
    logging.error("File not found or path is incorrect")
finally:
    my_file.close()
    output_file.close()
    logging.info("exit")
