from tree_sitter import Language, Parser
from PV import PV,builtPVsFromNode
import argparse
import logging


Language.build_library(
    # Store the library in the `build` directory
    "build/my-languages.so",
    # Include one or more languages
    ["tree-sitter-epics/epics-db"]
)

DB_LANGUAGE = Language("build/my-languages.so", "epics_db")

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
parser.add_argument("-f",
                    "--format",
                    choices=["csv","md"],
                    default="csv",
                    help="Output format. csv or md")

args = parser.parse_args()
arg_input = args.inputFile
arg_output = args.outputFile


if (args.verbosity == None):
    arg_debug = logging.WARNING
else:
    arg_debug = args.verbosity * 10

logging.basicConfig(level=arg_debug)

parserTree = Parser()
parserTree.set_language(DB_LANGUAGE)

with open(args.inputFile, 'r') as file:
    # Lire tout le contenu en une seule chaîne
    code = file.read()

tree = parserTree.parse(bytes(code, 'utf-8'))
root_node = tree.root_node
pv_list=builtPVsFromNode(root_node)
try:
    my_file = open(arg_input)
    open(arg_output, "w").close()
    output_file = open(arg_output, "a")
    if args.format=="md":
       logging.info("md format")
       if args.egu:            
            outputStr ="| Name  | Type| Unit | Description |\n| :--------------- |:---------------:|-----:| -----:|\n"
       else:               
            outputStr ="| Name  | Type|  Description |\n :--------------- |:---------------:| -----:|\n"
        
       output_file.write(outputStr)


    # Utiliser les objets PV comme nécessaire
    for pv_obj in pv_list:
        outputStr = pv_obj.printInfo(args.egu,args.format) + "\n"
        logging.info(outputStr)
        output_file.write(outputStr)                    

except IOError:
    my_file.close()
    output_file.close()
    logging.error("File not found or path is incorrect")
finally:
    my_file.close()
    output_file.close()
    logging.info("exit")
