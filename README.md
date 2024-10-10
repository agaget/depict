# DEPICT : Document EPICs daTabase
## Description
Script to extract records, their name, type and an eventual description put in comment above and format them into a csv  file or markdown file.   The engineering unit (`EGU`) can also been included with a dedicated option. If no comments is found above the PV the field DESC is used .

An option exists to apply the Depict script to all `.template` files in a given folder.

Input file
``` 
#HEADER of my file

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

record(ao, "$(PREFIX):myName2") {
        field(DESC, "desc of 3rd pv")
        field(SIZV,"1024")
        field(LEN,"1024")
        field(EGU,A)
}
``` 

Output file in CSV
``` 
; $(PREFIX):myName;ao;mV; test Description of my record ;
; $(PREFIX):myName2;ao;A;Description of my 2nd record ;
; $(PREFIX):myName3;ao;A;desc of 3rd pv;
``` 
Or in Markdown
``` 
| Name  | Type| Unit | Description |
| :--------------- | :---------| :-----| :-----|
| $(PREFIX):myName|ao|mV| test Description of my record |
| $(PREFIX):myName2|ao|A|Description of my 2nd record |
| $(PREFIX):myName3|ao|A|desc of 3rd pv|
``` 
equivalent to

| Name  | Type| Unit | Description |
| :--------------- | :---------| :-----| :-----|
| $(PREFIX):myName|ao|mV| test Description of my record |
| $(PREFIX):myName2|ao|A|Description of my 2nd record |
| $(PREFIX):myName3|ao|A|desc of 3rd pv|

## Build using Poetry

First, install Poetry.
Refer to the [Poetry](https://duckduckgo.com) for instructions.

To build the project,
you can run:

``` bash
poetry install
poetry build
```

##Execution

``` bash
poetry run depict -f md misc/example.template /tmp/yeah.md
```

```bash
poetry run depict -f md -egu -r misc/example_folder /tmp/depict_example
```

## Usage
 ```
usage: depict.py [-h] [-v {0,1,2,3,4,5}] [-egu] [-f {csv,md}] [-r] inputFile outputFile

Script to serialize EPICS records to csv file

positional arguments:
  inputFile             Input file, EPICS format, or folder if -r option is specified
  outputFile            Output file, or folder if -r option is specified

options:
  -h, --help            show this help message and exit
  -v {0,1,2,3,4,5}, --verbosity {0,1,2,3,4,5}
                        decrease output verbosity. 5 (Critical), 4 (Error), 3 (Warning, default), 2 (Info), 1 (Debug)
  -egu                  include engineering unit of the record
  -f {csv,md}, --format {csv,md}
                        Output format. csv or md. For md, '$' in the output file are escaped by preceeding them with '\'
  -r                    Recursively use depict on all .template files found in the input folder. New files are created in the output folder and have the
                        same name as the .template files but with .md or .csv extension, depending on the chosen format
 ``` 