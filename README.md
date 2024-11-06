# DEPICT : Document EPICs daTabase
## Description
Script to extract records, their name, type and an eventual description put in comment above and format them into a csv  file or markdown file. If no comments is found above the PV the field DESC is used .   

Any record field can be added to the output file thanks to the `--fields` argument.

An option exists to apply the Depict script to all `.db` and `.template` files located a given folder.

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
| Name  | Type| EGU | Description |
| :--------------- | :---------| :-----| :-----|
| $(PREFIX):myName|ao|mV| test Description of my record |
| $(PREFIX):myName2|ao|A|Description of my 2nd record |
| $(PREFIX):myName3|ao|A|desc of 3rd pv|
``` 
equivalent to

| Name  | Type| EGU | Description |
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
poetry run depict -f md -r misc/example_folder /tmp/depict_example
```

:warning: : `--fields` must be placed at the end of the command 
```bash
poetry run depict -f md -r misc/example_folder /tmp/depict_example --fields EGU DRVL DRVH
```

:warning: : `--fields` must be placed at the end of the command 
```bash
poetry run depict -f md -r --one-file misc/example_folder /tmp/depict_example/output.md --fields EGU DRVL DRVH
```

## Usage
 ```
usage: depict.py [-h] [-v {0,1,2,3,4,5}] [-f {csv,md}] [-r] [--fields [FIELDS ...]] [--one-file]
                 input output

Script to serialize EPICS records to csv file

positional arguments:
  input                 Input file, EPICS format. This argument must be a folder if -r option is
                        specified
  output                Output file. This argument must be a folder if -r option is specified, but must
                        be a file if -r and --one-file options are both specified

options:
  -h, --help            show this help message and exit
  -v {0,1,2,3,4,5}, --verbosity {0,1,2,3,4,5}
                        decrease output verbosity. 5 (Critical), 4 (Error), 3 (Warning, default), 2
                        (Info), 1 (Debug)
  -f {csv,md}, --format {csv,md}
                        Output format. csv or md. For md, '$' in the output file are escaped by
                        preceeding them with '\'
  -r, --recursive       Recursively use depict on all .template files found in the input folder. New
                        files are created in the output folder and have the same name as the .template
                        files but with .md or .csv extension, depending on the chosen format
  --fields [FIELDS ...]
                        list of record fields to be included. Needs to be placed AFTER positional
                        arguments
  --one-file            Used with --recursive option : output is a single file. When this option is
                        specified, output argument must be a file.
 ``` 