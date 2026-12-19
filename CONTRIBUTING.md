# Contributing to vibe-cad

Thanks for using vibe-cad! Contributions are welcome.

## Reporting issues

Found a bug, have a feature request, or hit a wall while modeling?
[Open an issue](https://github.com/lardahle/vibe-cad/issues/new) with:

- What you were trying to do
- What happened (error messages, screenshots, model exports)
- Your OS, Python version, and `cad --version` output

## Suggesting models or templates

If you've made a useful parametric model, share it as an issue or pull request.
Good templates are:

- Parametric (dimensions in a named parameter block at the top)
- Print-tested on at least one printer
- Commented with the printer and settings used

## Pull requests

1. Fork the repo
2. Create a branch (`git checkout -b my-change`)
3. Make your changes
4. Test that `./setup.sh` still works
5. Open a pull request

## PCBA ideas

If you design something that needs electronics, Claude logs it in
`pcba-ideas/LOG.md`. Review the log and open an issue tagged `pcba-idea`
if you think it's worth pursuing as a real hardware project.

## Code of conduct

Be kind. This is a hobby project for making things with 3D printers.
