#! /usr/bin/env python

import re
import sys
import logging
import argparse


class PV:

    def __init__(self, name, type, unit="", description=""):
        self.name = name
        self.type = type
        self.description = description
        self.unit = unit

    def print(self,egu):
        logging.info("Find the following PV: " + self.name + ";" + self.type +
                    ";" + self.description)
        csv_line=self.name + ";" + self.type + ";" + self.description
        if egu is True:
            logging.info("Find the following PV: " + self.name + ";" + self.type +
                        ";" + self.unit + ";" + self.description)
            csv_line=self.name + ";" + self.type + ";" + self.unit + ";" + self.description
        return csv_line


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
parser.add_argument("-egu", action="store_true", help="include engineering unit of the record")

args = parser.parse_args()
arg_input = args.inputFile
arg_output = args.outputFile
if (args.verbosity == None):
    arg_debug = logging.WARNING
else:
    arg_debug = args.verbosity * 10

logging.basicConfig(level=arg_debug)
isComment = False
isRecord = False
commentMatch = "#.*"
unit = ""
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
                name = m.group('name')
                type = m.group('type')
                isRecord = True
            else:
                #Engineering unit
                if (args.egu is True) :
                    m = re.search(
                        r"(\s)*field(\s)*\((\s)*EGU(\s)*,(\s)*\"*(?P<unit>[a-zA-Z0-9/.]+)\"*",
                        line)
                    if m is not None:
                        logging.debug(line + " is an engineering unit")
                        unit = m.group('unit')
                #Blank line for end of the record
                m = re.search(r"^(\s)*$", line)
                if m is not None and isRecord is True:
                    pv = PV(name, type, unit, description)
                    outputStr = pv.print(args.egu) + "\n"
                    output_file.write(outputStr)
                    isRecord = False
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
