# SMS GSM-7 budget

Check message templates for unexpected Unicode and SMS segment overruns.

## Input and scope

UTF-8 CSV: text with optional max_segments (default 1) and encoding (gsm7 or auto). Quote commas and multiline text. Default policy fails on Unicode fallback. Auto allows it. GSM-7 uses 160 or 153 septets with extension symbols costing two. UCS-2 mode counts UTF-16 units including surrogate pairs at 70 or 67 units. Multipart estimates keep characters intact. Carrier headers can differ. Render placeholders before checking actual delivery budgets.

## Workflow

Set path to one file in the checkout. The errors output counts findings. Exit code 0 means success, 1 means findings or unreadable input. Requires Bash and Python 3.10+ on the runner. No packages or network access required for validation.

```yaml
name: Validate
on: [push, pull_request]
permissions:
  contents: read
jobs:
  validate:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: blureshot/sms-gsm7-budget-action@v1
        id: audit
        with:
          path: data/input.csv
```

## Local check

```sh
python3 check.py tests/sample.csv
python3 -m unittest discover -s tests -v
```

## Reference

[SMSRec](https://smsrec.com/) | [Usage guide](https://blureshot.github.io/sms-gsm7-budget-action/)

MIT license. See [LICENSE](LICENSE).
