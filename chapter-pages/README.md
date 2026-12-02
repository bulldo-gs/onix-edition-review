# Can the publisher release these chapter page ranges?

**Hold both full exports.** Moving the chapter pagination to its schema-defined location reveals missing chapter information in two Open Book Publishers records. The page labels, counts and chapter identifiers can be recovered intact. A metadata editor still needs to supply authoritative chapter identification before handing either complete export to a recipient.

## Review one chapter

Download [the chapter register and practice files](https://github.com/bulldo-gs/onix-edition-review/releases/tag/2026-12-02-chapter-pages). Open `chapter-page-review.xlsx` and filter **Chapter register** by chapter DOI. In *Engaging Researchers with Data Management*, chapter `10.11647/OBP.0185.24` begins at page 2, ends at page 13 and carries a supplied count of 11. The seven edition rows let you compare the original values with the review copy. Keep the supplied count until the publisher confirms a correction. The **Sources** tab identifies each historical snapshot.

| Book | Products | Distinct chapter DOIs | Chapter entries across products | Full-file result |
| --- | ---: | ---: | ---: | --- |
| Engaging Researchers with Data Management | 7 | 24 | 168 | Hold all 168 entries |
| Non-communicable Disease Prevention | 7 | 10 | 70 | Hold all 70 entries |

## Reproduce the three checks

Extract the practice ZIP, then run these commands **inside the extracted folder**. Use a fresh output filename for each run. Install the validator once in a Python environment.

```sh
python3 -m pip install onixcheck==0.9.12
python3 review.py obp-0185.xml held-0185.xml
python3 review.py obp-0195.xml held-0195.xml
```

The script reads the supplied dated snapshots, runs the validator three times and writes a new review copy. A completed review with this known metadata gap exits **3**. An existing output file stays intact. The script reports a different error if the input has changed. Compare a passing edition-identity control separately with `onixcheck edition-identity.xml`.

1. In the original each chapter has a `PageRun` beside `TextItem`. The validator reports that first unexpected element.
2. Moving only `PageRun` into `TextItem` exposes the sibling `NumberOfPages` in the same invalid position.
3. Moving both inside `TextItem` in the prescribed order reveals missing information in `ContentItem`. This schema requires either `ComponentTypeName` or a `TitleDetail` branch, with other qualifications permitted. Neither source supplies either one at chapter level. The book title elsewhere in the product describes the book.

The validator used the reference-tag ONIX 3.0 XSD bundled with onixcheck 0.9.12, revision 8, revised December 11, 2025. In that schema `TextItemType` and optional identifiers precede `PageRun`, followed by the optional `NumberOfPages`. The script reverses both moves on a separately parsed review copy and compares the complete canonical XML to the source, including every product, identifier, title, chapter page value and header timestamp. The original files retain their original bytes. No missing chapter title is inferred.

[onixcheck and installation](https://github.com/titusz/onixcheck) · [ONIX for Books](https://www.editeur.org/83/Overview/)

## Source and reuse

The ZIP contains historical Thoth metadata snapshots for [OBP.0185](https://export.thoth.pub/specifications/onix_3.0::thoth/work/2b63a26d-0db1-4200-983f-8b69d9821d8b) and [OBP.0195](https://export.thoth.pub/specifications/onix_3.0::thoth/work/81fd0c37-9aa1-4e3d-ae06-1d52e2c87d86). Live exports may change. Open Book Publishers makes Thoth metadata available under [CC0](https://www.openbookpublishers.com/libraries/marc-records). Code and workbook are MIT licensed. Recipient-specific acceptance requires a separate check.
