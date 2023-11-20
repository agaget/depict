# DEPICT : Document EPICs daTabase
## Description
Script to extract records, their name, type and an eventual description put in comment above and format them into a csv  file or markdown file.   The engineering unit (`EGU`) can also been included with a dedicated option.
Input file
``` 
#Description of my record
record(ao, "$(PREFIX):myName") {
        field(SIZV,"1024")
        field(LEN,"1024")
        field(EGU ,"mV")
}

#Description of my 2nd record
record(ao, "$(PREFIX):myName2") {
        field(SIZV,"1024")
        field(LEN,"1024")
        field(EGU,A)
}

``` 

Output file in CSV
``` 
$(PREFIX):myName;ao;mV;Description of my record
$(PREFIX):myName2;ao;A;Description of my 2nd record

``` 
Or in Markdown
``` 
| Name  | Type| Unit | Description |
| :--------------- |:---------------:|-----:| -----:|
| $(PREFIX):myName | ao | mV | Description of my record | 
| $(PREFIX):myName2 | ao | A | Description of my 2nd record | 

``` 
equivalent to

| Name  | Type| Unit | Description |
| :--------------- |:---------------:|-----:| -----:|
| $(PREFIX):myName | ao | mV | Description of my record | 
| $(PREFIX):myName2 | ao | A | Description of my 2nd record | 


## Usage
 ```
usage: depict.py [-h] [-v {0,1,2,3,4,5}] [-egu] [-f {csv,md}] inputFile outputFile

Script to serialize EPICS records to csv file

positional arguments:
  inputFile             Input file, EPICS format
  outputFile            Output file, simple csv format

optional arguments:
  -h, --help            show this help message and exit
  -v {0,1,2,3,4,5}, --verbosity {0,1,2,3,4,5}
                        decrease output verbosity. 5 (Critical), 4 (Error), 3
                        (Warning, default), 2 (Info), 1 (Debug)
  -egu                  include engineering unit of the record
  -f {csv,md}, --format {csv,md}
                        Output format. csv or md
 ``` 