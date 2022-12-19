import re
import sys


def eprint(*args, **kwargs):
        print(*args, file=sys.stderr,**kwargs)

class PV:

    def __init__(self, name, type, description=""):
        self.name = name
        self.type = type
        self.description = description

    def print(self):
        return self.name + ";" + self.type + ";" + self.description


if len(sys.argv) != 3:
    eprint("Usage: python3 depict.py inputFile outputFile")
    sys.exit()
    
arg = sys.argv[0]
output = sys.argv[1]
my_file = open(arg)
output_file = open(output, "a")
isComment = False
commentMatch = "#.*"
description = ""
try:
    for line in my_file:
        #Description
        m = re.search(r"#+(?P<desc>.*)", line)
        if m is not None:
            description = m.group('desc')
            isComment = True
        else:
            #Record
            m = re.search(
                r"record(\s)*\((\s)*(?P<type>[a-zA-Z]+)(\s)*,(\s)*\"(?P<name>[a-zA-Z0-9(){}$_:-]+)\"",
                line)
            if m is not None:
                pv = PV(m.group('name'), m.group('type'), description)
                outputStr = pv.print() + "\n"
                output_file.write(outputStr)
                print(outputStr)

            isComment = False
            description = ""

except IOError:
    print("File not found or path is incorrect")
finally:
    print("exit")
my_file.close()
output_file.close()
