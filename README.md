# DEPICT : Document EPICs daTabase
## Description
Script to extract records, their name, type and an eventual description put in comment above and format them into a csv  file.
Input file
``` 
#Description of my record
record(ao, "$(PREFIX):myName") {
        field(SIZV,"1024")
        field(LEN,"1024")
}

#Description of my 2nd record
record(ao, "$(PREFIX):myName2") {
        field(SIZV,"1024")
        field(LEN,"1024")
}

``` 

Output file
``` 
$(PREFIX):myName;ao;Description of my record
$(PREFIX):myName2;ao;Description of my 2nd record

``` 

## Usage
 ```
usage: depict.py [-h] [-v {0,1,2,3,4,5}] inputFile outputFile

Script to serialize EPICS records to csv file

positional arguments:
  inputFile             Input file, EPICS format
  outputFile            Output file, simple csv format

options:
  -h, --help            show this help message and exit
  -v {0,1,2,3,4,5}, --verbosity {0,1,2,3,4,5}
                        decrease output verbosity. 5 (Critical), 4 (Error), 3 (Warning, default), 2 (Info), 1 (Debug)
 ``` 