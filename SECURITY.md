# Security and data

free-time-clock reads local CSV files, writes local reports and does not send data anywhere.

- **Report a vulnerability privately** in the Security tab of this repository (*Report a vulnerability*) or by email to philipp.gandolfi@gmail.com. Include a minimal example with SYNTHETIC records. You will get an answer within a week.
- **Never post real data.** Issues, pull requests and discussions are public. Keep invoices, container numbers, names, account details and correspondence out of them; SYNTHETIC rows are enough. Review a report before you share it.
- **Check a release before you use it.** From the first release on, every release file carries signed build provenance. Verify a download with `gh attestation verify <file> --repo philipp-gandolfi/free-time-clock`.
