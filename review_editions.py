"""Select a paperback and its related EPUB for an offline ONIX 3.0 identity review."""
import argparse
import copy
import csv
import datetime
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

NS = "http://ns.editeur.org/onix/3.0/reference"
ET.register_namespace("", NS)
FORM_FIELDS = {"paperback": ("BC", None), "epub": ("EB", "E101")}


def tag(name):
    return f"{{{NS}}}{name}"


def isbn13(value):
    digits = value.strip().replace("-", "").replace(" ", "")
    if len(digits) != 13 or not digits.isascii() or not digits.isdigit() or not digits.startswith(("978", "979")):
        raise ValueError(f"Expected a 13-digit ISBN, got {value!r}.")
    if sum(int(n) * (1 if i % 2 == 0 else 3) for i, n in enumerate(digits)) % 10:
        raise ValueError(f"ISBN {value!r} has a wrong check digit.")
    return digits


def identifiers(record):
    return [el.findtext(tag("IDValue")) for el in record.findall(tag("ProductIdentifier"))
            if el.findtext(tag("ProductIDType")) == "15"]


def read_register(file):
    with file.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        if not {"edition", "isbn13"}.issubset(reader.fieldnames or []):
            raise ValueError("The register needs edition and isbn13 columns.")
        pairs = [((row["edition"] or "").strip().lower(), isbn13(row["isbn13"] or "")) for row in reader if any(row.values())]
    if len(pairs) != 2 or set(form for form, _ in pairs) != set(FORM_FIELDS):
        raise ValueError("Include one paperback and one EPUB row.")
    if pairs[0][1] == pairs[1][1]:
        raise ValueError("Paperback and EPUB share one ISBN. Check both against the publisher.")
    return pairs


def selected_products(source, pairs):
    root = ET.parse(source).getroot()
    if root.tag != tag("ONIXMessage") or root.get("release") != "3.0":
        raise ValueError("Supply a reference-tag ONIX 3.0 source file.")
    products = root.findall(tag("Product"))
    selections = []
    for form, isbn in pairs:
        matches = [p for p in products if isbn in identifiers(p)]
        if len(matches) != 1:
            raise ValueError(f"Expected one publisher product with ISBN {isbn}, found {len(matches)}.")
        product = matches[0]
        if identifiers(product) != [isbn]:
            raise ValueError(f"Publisher product for {isbn} has conflicting or repeated ISBN-13 identifiers.")
        detail = product.find(tag("DescriptiveDetail"))
        form_code, detail_code = FORM_FIELDS[form]
        if detail is None or detail.findtext(tag("ProductForm")) != form_code or (
                detail_code and detail_code not in [v.text for v in detail.findall(tag("ProductFormDetail"))]):
            raise ValueError(f"The publisher did not identify {isbn} as the selected {form}.")
        selections.append(product)
    return selections


def identity_sample(pairs, products):
    message = ET.Element(tag("ONIXMessage"), release="3.0")
    header = ET.SubElement(message, tag("Header"))
    sender = ET.SubElement(header, tag("Sender"))
    ET.SubElement(sender, tag("SenderName")).text = "bulldo.gs offline edition review"
    ET.SubElement(header, tag("SentDateTime")).text = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%d")
    for index, (_, isbn) in enumerate(pairs):
        source = products[index]
        counterpart = pairs[1-index][1]
        related = [r for r in source.findall(f"{tag('RelatedMaterial')}/{tag('RelatedProduct')}")
                   if "06" in [v.text for v in r.findall(tag("ProductRelationCode"))] and counterpart in identifiers(r)]
        if not related:
            raise ValueError(f"Publisher source does not link {isbn} to {counterpart} as an alternative format.")
        product = ET.SubElement(message, tag("Product"))
        ET.SubElement(product, tag("RecordReference")).text = "bulldo.gs-offline-review-" + isbn
        ET.SubElement(product, tag("NotificationType")).text = "03"
        for identifier in source.findall(tag("ProductIdentifier")):
            if identifier.findtext(tag("ProductIDType")) == "15":
                product.append(copy.deepcopy(identifier))
        product.append(copy.deepcopy(source.find(tag("DescriptiveDetail"))))
        block = ET.SubElement(product, tag("RelatedMaterial"))
        block.append(copy.deepcopy(related[0]))
    ET.indent(message, space="  ")
    return ET.ElementTree(message)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("register", type=Path)
    parser.add_argument("source", type=Path)
    args = parser.parse_args()
    try:
        pairs = read_register(args.register)
        message = identity_sample(pairs, selected_products(args.source, pairs))
    except (ValueError, ET.ParseError, OSError, csv.Error) as exc:
        parser.exit(1, f"Hold: {exc}\n")
    message.write(sys.stdout.buffer, encoding="utf-8", xml_declaration=True)


if __name__ == "__main__":
    main()
