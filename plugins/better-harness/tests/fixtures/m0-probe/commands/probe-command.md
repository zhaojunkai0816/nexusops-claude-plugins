---
description: M0 test command. Echo a unique marker and the exact supplied arguments.
disable-model-invocation: true
---

# M0 Command Probe

This command exists only to test legacy plugin command discovery and explicit user invocation.

Return these lines exactly, substituting the received arguments:

- M0_COMMAND_MARKER: BH_M0_COMMAND_20261221
- M0_ARGUMENTS: $ARGUMENTS

Do not read or modify any files. Do not run shell commands. Do not delegate.
