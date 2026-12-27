# Security Policy

## Supported versions

Security fixes are generally provided for the latest minor release on the `main` branch. Older versions may not receive backports.

## Reporting a vulnerability

Please do not open a public issue for a suspected security vulnerability. Instead, use GitHub's **Report a vulnerability** feature under the repository's Security tab, or contact the maintainers privately.

Include as much of the following as possible:

- A description of the issue and its potential impact.
- Steps to reproduce it.
- The affected version or commit.
- Any proof-of-concept code or sample file.
- Your suggested remediation, if available.

We will acknowledge reports and work with you to coordinate disclosure.

## Security notes

- GuitarTab AI processes local files by default.
- Audio transcription may download or load a model through the optional Basic Pitch dependency.
- Do not run untrusted MIDI or audio files with elevated privileges.
- This project does not provide a hosted service and does not upload user audio by default.
