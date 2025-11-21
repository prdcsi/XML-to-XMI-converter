import xml.etree.ElementTree as ET
import uuid

def generate_xmi_id():
    return str(uuid.uuid4())

def xml_to_xmi(input_xml_path, output_xmi_path):
    # Парсим входной XML
    tree = ET.parse(input_xml_path)
    root = tree.getroot()

    if root.tag != "sequence":
        raise ValueError("Ожидался корневой элемент <sequence>")

    diagram_name = root.attrib.get("name", "SequenceDiagram")

    # Создаём корневой элемент XMI
    model = ET.Element("uml:Model", {
        "xmi:version": "2.1",
        "xmlns:xmi": "http://schema.omg.org/spec/XMI/2.1",
        "xmlns:uml": "http://www.omg.org/spec/UML/20110707",
        "name": "Model"
    })

    interaction = ET.SubElement(model, "packagedElement", {
        "xmi:type": "uml:Interaction",
        "name": diagram_name,
        "xmi:id": generate_xmi_id()
    })

    # Собираем lifelines и присваиваем им ID
    lifelines = {}
    for idx, lf in enumerate(root.findall("lifeline")):
        name = lf.get("name")
        if not name:
            continue
        lifeline_id = generate_xmi_id()
        lifelines[name] = lifeline_id
        ET.SubElement(interaction, "lifeline", {
            "xmi:id": lifeline_id,
            "name": name
        })

    # Собираем сообщения и создаём occurrence specifications
    messages = root.findall("message")
    for msg in messages:
        from_name = msg.get("from")
        to_name = msg.get("to")
        msg_name = msg.get("name", "")
        msg_type = msg.get("type", "synchCall")  # synchCall, asynchCall, reply

        if from_name not in lifelines or to_name not in lifelines:
            print(f"Предупреждение: пропущено сообщение из-за отсутствующего lifeline: {msg_name}")
            continue

        # Создаём точки отправки и приёма
        send_event_id = generate_xmi_id()
        recv_event_id = generate_xmi_id()

        ET.SubElement(interaction, "fragment", {
            "xmi:type": "uml:OccurrenceSpecification",
            "xmi:id": send_event_id,
            "covered": lifelines[from_name]
        })

        ET.SubElement(interaction, "fragment", {
            "xmi:type": "uml:OccurrenceSpecification",
            "xmi:id": recv_event_id,
            "covered": lifelines[to_name]
        })

        # Создаём сообщение
        ET.SubElement(interaction, "message", {
            "xmi:id": generate_xmi_id(),
            "name": msg_name,
            "messageSort": msg_type,
            "sendEvent": send_event_id,
            "receiveEvent": recv_event_id
        })

    # Сохраняем XMI
    tree_out = ET.ElementTree(model)
    ET.indent(tree_out, space="  ", level=0)  # Только в Python 3.9+
    tree_out.write(output_xmi_path, encoding="utf-8", xml_declaration=True)

    print(f"✅ XMI сохранён в: {output_xmi_path}")


if __name__ == "__main__":
    import sys
    if len(sys.argv) != 3:
        print("Использование: python xml_to_xmi.py <входной.xml> <выходной.xmi>")
        print("Пример: python xml_to_xmi.py sequence.xml diagram.xmi")
        sys.exit(1)

    input_file = sys.argv[1]
    output_file = sys.argv[2]
    xml_to_xmi(input_file, output_file)