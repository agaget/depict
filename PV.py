import logging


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

    def print(self):
        output="PV : " + self.record_name + " (" + self.record_type + ")\n"
        output+="Description : " + self.description +"\n"
        for name, value in self.fields:
            output+="Field : " + name + " = " + value +"\n"
        return output

    def printInfo(self, fields, format):
        if format == "csv":
            separator = ";"
        elif format == "md":
            separator = "|"

        outputField = ""
        for field in fields:
            outputField += field + separator
        output = (
            self.record_name
            + separator
            + self.record_type
            + separator
            + outputField
            + self.description
            + separator
        )
        logging.info("Print the following PV: " + output)
        return output


def builtPVsFromNode(root_node):
    logging.info("Building PVs from node")
    # logging.debug(root_node)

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

            # Parcourir les nœuds enfants de l'enregistrement
            for record_child in child.children:
                if record_child.type == "record_type":
                    record_type_node = record_child
                elif record_child.type == "record_name":
                    record_name_node = record_child
                elif record_child.type == "field":
                    field_name = ""
                    field_value = ""

                    # Parcourir les nœuds enfants du champ
                    for field_child in record_child.children:
                        if field_child.type == "field_name":
                            field_name = field_child.text.decode("utf-8")
                        if field_child.type == "string":
                            field_value = field_child.text.decode("utf-8")

                    fields.append((field_name, field_value))

            if record_type_node and record_name_node:
                record_type = record_type_node.text.decode("utf-8")
                record_name = record_name_node.text.decode("utf-8")

                # Créer un objet PV et l'ajouter à la liste
                pv_obj = PV(record_type, record_name, fields, comment)
                pv_list.append(pv_obj)
        
    logging.debug("List of PVs found ")
    for pv in pv_list:
        logging.debug(pv.print())
    return pv_list
