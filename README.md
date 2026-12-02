# Two formats, one title, two ISBNs

A small press is preparing a paperback and an EPUB for a metadata handoff. The ISBN in each spreadsheet row has a valid check digit. One was pasted into the wrong row.

Use [the edition register and practice files](https://github.com/bulldo-gs/onix-edition-review/releases/tag/v1.0.0) to review the two editions of *Engaging Researchers with Data Management: The Cookbook*, published by Open Book Publishers.

## Repair the register in Google Sheets or Excel

1. Open `edition-register.xlsx`. Both rows say **Hold: duplicate ISBN**.
2. Open the **Publisher source** tab and compare its two identifiers with the [publisher’s book](https://doi.org/10.11647/OBP.0185) and the [Thoth ONIX record](https://export.thoth.pub/specifications/onix_3.0::thoth/work/2b63a26d-0db1-4200-983f-8b69d9821d8b). The paperback ends in **7979**. The EPUB ends in **8006**.
3. Change the EPUB row to **9781783748006**. Both decisions should become **Matches publisher**. Save the Editions tab as CSV. The two-row corrected control is `editions.csv`.

## Generate the identity sample

Extract the practice ZIP to a folder. Run the following command there with Python 3, substituting your exported CSV filename if needed.

```sh
python3 review_editions.py editions.csv thoth-source.xml > reviewed.xml
```

The script checks each ISBN’s prefix and check digit, finds the corresponding product in the independent publisher metadata, checks its format and verifies that each edition identifies the other as an alternative format. Check the command’s exit status before using its output. A failed review produces no XML. Redirect to a fresh filename to preserve a previous review.

Run `onixcheck reviewed.xml` with [onixcheck](https://github.com/titusz/onixcheck) to validate the sample’s XML structure. Open `edition-identity.xml` for an already generated example. You will find two Product elements, a paperback (BC) and a digital product (EB) with EPUB detail E101. Each names the other’s ISBN in RelatedProduct. The script accepts another pair when the supplied reference-tag ONIX 3.0 file contains both products and their reciprocal type-06 relations.

The exercise generates an offline identity review. The included output passes onixcheck 0.9.12. That validator reports PageRun errors in the source export’s chapter-level content, which is outside the identity sample. A distributor will request additional material such as availability, territory, contributor or price information and may use a different ONIX profile. This release does not send records or allocate ISBNs.

## Sources and reuse

The included source snapshot is the seven-format [Thoth publication export](https://export.thoth.pub/specifications/onix_3.0::thoth/work/2b63a26d-0db1-4200-983f-8b69d9821d8b). Thoth and Open Book Publishers release these metadata under [CC0](https://www.openbookpublishers.com/libraries/marc-records). The source book’s publication rights are separate. The practice workbook and Python script are provided under the MIT license in this repository.

[Trade guidance for different product forms](https://www.bowker.com/siteassets/files/pdf-files/onix_submission_guidelines.pdf) · [Related author and publisher accounting exercises](https://bulldo.gs/demos/author-royalties/#edition-register)

## Chapter page ranges in a full export

What happens to the chapter records outside the edition sample? A second exercise follows 34 chapter DOIs across fourteen editions. Compare the original page labels and counts in the register, and see which remaining metadata gap keeps both complete exports on hold. [Chapter page review](chapter-pages/README.md)
