# PCBA ideas

When a 3D modeling project involves electronics — sensors, LEDs, motors,
batteries, microcontrollers — Claude logs a summary here.

Review `LOG.md` periodically. If an idea could become a PCB assembly project,
tell the repo owner.

## How it works

Claude appends entries to `LOG.md` automatically when electronics come up in a
design conversation. Each entry has a date and a short description of the idea.

## NZ hardware design template

For ideas that mature into real hardware projects, the
[NZ ai-hardware-design-template](https://github.com/NielsonZoltan/ai-hardware-design-template)
provides a phase-gated process with KiCad integration. It can be added to this
repo as a submodule:

```bash
git submodule add https://github.com/NielsonZoltan/ai-hardware-design-template.git reference/nz-hardware-template
```
