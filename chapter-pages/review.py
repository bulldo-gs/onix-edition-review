"""Reproduce the three validation results for one of the two supplied snapshots."""
import argparse
import hashlib
import io
import sys
from copy import deepcopy
from importlib.metadata import version
from pathlib import Path

from lxml import etree
from onixcheck import validate

SNAPSHOTS = {
    'd90fa93d2dcac35abd2be3f2060e7851e4f35c46e20b291857950d854a7269bc': 168,
    '9cf17ee8401d7e774a653dbb5e9fd9b70e7039ced68c798eb1225c7a44902a04': 70,
}
NS = {'o': 'http://ns.editeur.org/onix/3.0/reference'}


def move_fields(source, fields):
    tree = deepcopy(source)
    for item in tree.xpath('//o:ContentItem', namespaces=NS):
        text = item.find('o:TextItem', NS)
        for field in fields:
            text.append(item.find('o:' + field, NS))
    return tree


def encoded(tree):
    return etree.tostring(tree, encoding='UTF-8', xml_declaration=True)


def check_result(data, count, message):
    stream = io.BytesIO(data)
    stream.name = 'snapshot.xml'
    errors = validate(stream)
    if len(errors) != count or not all(message in str(error) for error in errors):
        raise ValueError('Validator output differs from the documented snapshot result.')
    print(f'{len(errors)} errors | {errors[0].message}')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('snapshot', type=Path)
    parser.add_argument('held_copy', type=Path, help='Fresh output filename')
    args = parser.parse_args()
    if version('onixcheck') != '0.9.12':
        parser.error('This comparison uses onixcheck 0.9.12.')
    original = args.snapshot.read_bytes()
    count = SNAPSHOTS.get(hashlib.sha256(original).hexdigest())
    if count is None:
        parser.error('Choose either unmodified snapshot from this exercise.')
    source = etree.parse(io.BytesIO(original))
    print('1. Original export')
    check_result(original, count, "Element 'PageRun': This element is not expected")
    print('2. PageRun moved into TextItem')
    check_result(encoded(move_fields(source, ['PageRun'])), count,
                 "Element 'NumberOfPages': This element is not expected")
    print('3. PageRun and NumberOfPages moved into TextItem')
    held = encoded(move_fields(source, ['PageRun', 'NumberOfPages']))
    check_result(held, count, "Element 'ContentItem': Missing child element(s)")
    # Reverse the two moves on the serialized candidate. Checking the complete
    # canonical documents also covers header, product identities, titles and prices.
    undo = etree.parse(io.BytesIO(held))
    for item in undo.xpath('//o:ContentItem', namespaces=NS):
        text = item.find('o:TextItem', NS)
        for field in ('PageRun', 'NumberOfPages'):
            item.append(text.find('o:' + field, NS))
    if etree.tostring(undo, method='c14n') != etree.tostring(source, method='c14n'):
        raise ValueError('Full XML comparison failed after reversing the moves.')
    with args.held_copy.open('xb') as output:
        output.write(held)
    print(f'HOLD | Wrote {args.held_copy}. The content identification is incomplete.')
    return 3


if __name__ == '__main__':
    try:
        sys.exit(main())
    except (OSError, ValueError) as error:
        sys.exit(str(error))
