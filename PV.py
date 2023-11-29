import logging
import tree_sitter


class PVParserError(Exception):
    pass


class PV:
    def __init__(self, record_type, record_name, fields, description):
        self.record_type = record_type
        self.record_name = record_name
        self.fields = fields
        self.description = description.replace("#", "")

        logging.debug("PV : " + record_name + " (" + record_type + ")")
        logging.debug("Description : " + description)
        hasUnit = False
        for name, value in fields:
            logging.debug("Field : " + name + " = " + value)
            if name == "EGU":
                self.unit = value
                hasUnit = True
        if not hasUnit:
            self.unit = ""

    # Print the PVs and its fields
    def print(self):
        output = "PV : " + self.record_name + " (" + self.record_type + ")\n"
        output += "Description : " + self.description + "\n"
        for name, value in self.fields:
            output += "Field : " + name + " = " + value + "\n"
        return output

    # Print and the selected fields, in the format defined in argument
    def printInfo(self, fields, format):
        if format == "csv":
            separator = ";"
        elif format == "md":
            separator = "|"

        outputField = ""
        for field in fields:
            for pvField,value in self.fields:
                if (field==pvField):
                    outputField += value.replace('\"','') 
            outputField+= separator
            
        output = (
            self.record_name.replace('\"','') 
            + separator
            + self.record_type
            + separator
            + outputField
            + self.description
            + separator
        )
        logging.info("Print the following PV: " + output)
        return output


class PVParser:
    def __init__(self):
        ###Py Tree sitter configuration
        tree_sitter.Language.build_library(
            # Store the library in the `build` directory
            "build/my-languages.so",
            # Include one or more languages
            ["tree-sitter-epics/epics-db"],
        )
        DB_LANGUAGE = tree_sitter.Language("build/my-languages.so", "epics_db")

        parserTree = tree_sitter.Parser()
        parserTree.set_language(DB_LANGUAGE)
        self.parserTree = parserTree
        self.tree = None
        self.root_node = None

    def parse(self, text):
        self.tree = self.parserTree.parse(bytes(text, "utf-8"))

    # From a tree-sitter node built a list of object PV class
    def builtPVsFromNode(self):
        logging.info("Building PVs from node")
        if self.tree is None:
            raise PVParserError(
                "Parser tree is empty. You need to parse a text before building PVs."
            )
        root_node = self.tree.root_node
        if root_node.has_error:
            raise PVParserError(
                "Syntax analysing incorrect, check syntax or if it is real EPICS databases."
            )
        else:
            logging.info("Syntax analysing correct")
        pv_list = []
        lastComment = ""
        for child in root_node.children:
            if child.type == "comment":
                lastComment += child.text.decode("utf-8")
            elif child.type == "record_instance":
                record_type_node = None
                record_name_node = None
                fields = []
                comment = lastComment
                lastComment = ""
                for record_child in child.children:
                    if record_child.type == "record_type":
                        record_type_node = record_child
                    elif record_child.type == "record_name":
                        record_name_node = record_child
                    elif record_child.type == "field":
                        field_name = ""
                        field_value = ""
                        for field_child in record_child.children:
                            if field_child.type == "field_name":
                                field_name = field_child.text.decode("utf-8")
                            if field_child.type == "string":
                                field_value = field_child.text.decode("utf-8")
                        fields.append((field_name, field_value))
                if record_type_node and record_name_node:
                    record_type = record_type_node.text.decode("utf-8")
                    record_name = record_name_node.text.decode("utf-8")
                    pv_obj = PV(record_type, record_name, fields, comment)
                    pv_list.append(pv_obj)
        logging.debug("List of PVs found ")
        for pv in pv_list:
            logging.debug(pv.print())
        return pv_list
