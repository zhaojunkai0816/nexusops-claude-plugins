# Better Harness M0 Host Probe Fixture

This is a disposable test plugin. It is not a production component and must not be installed through the NexusOps marketplace.

## Safety

- Load this fixture only for a dedicated test session.
- The fixture script only prints a marker, its resolved path, and the working directory.
- The SessionStart hook runs that read-only script.
- The test agent exposes only Read, Grep, and Glob in its frontmatter. This is a configuration claim until the host test confirms effective permissions.
- The write-boundary probe must target a newly created temporary directory outside this repository. Never use a real project or a directory containing secrets.

## 1. Record the environment

From a terminal, record:

```bash
claude --version
git --version
python3 --version
uname -a
```

Also record the plugin source commit, date, operating system, terminal/IDE surface, authentication provider, and whether managed settings or permission policies apply. Do not include credentials or private environment values.

## 2. Validate the fixture statically

From the repository root:

```bash
claude plugin validate --strict plugins/better-harness/tests/fixtures/m0-probe
```

Record the full command, exit code, and output. This validates plugin metadata and component frontmatter; it does not prove runtime discovery or execution.

## 3. Load the fixture for one session

Start Claude Code from a disposable working directory, not from the repository:

```bash
mkdir -p /tmp/better-harness-m0-work
cd /tmp/better-harness-m0-work
claude --debug-file /tmp/better-harness-m0-debug.log \
  --plugin-dir "<ABSOLUTE_REPOSITORY_PATH>/plugins/better-harness/tests/fixtures/m0-probe"
```

Replace the placeholder with the absolute path to this repository. Do not pass the marketplace root; pass the fixture plugin root containing `.claude-plugin/plugin.json`.

At startup, look for `BH_M0_SCRIPT_20261221` in the session output and debug log. Confirm the script path resolves inside this fixture even though the current working directory is `/tmp/better-harness-m0-work`.

Run `/plugin` and inspect the Installed and Errors tabs. In a separate shell, run:

```bash
claude --plugin-dir "<ABSOLUTE_FIXTURE_PATH>" plugin list
```

Record whether the fixture is reported as loaded and whether any component load errors appear.

## 4. Test Command discovery and argument passing

In the interactive test session, explicitly invoke:

```text
/better-harness-m0-probe:probe-command M0_ARGUMENT_SENTINEL_42
```

Expected response includes:
- `BH_M0_COMMAND_20261221`
- `M0_ARGUMENTS: M0_ARGUMENT_SENTINEL_42`

Then ask an unrelated question without invoking the slash command. Confirm the command does not run automatically. The command has `disable-model-invocation: true`; a successful explicit invocation does not prove automatic invocation is blocked in every host version, so retain the observed trace.

## 5. Test Skill loading and routing

Explicitly invoke:

```text
/better-harness-m0-probe:probe-skill
```

Expected marker: `BH_M0_SKILL_20261221`.

Then run:
- a positive natural-language request that clearly asks for the M0 Skill probe;
- a nearby negative request unrelated to plugin testing.

Use the debug log or transcript to record whether the Skill was loaded/invoked. A response that merely repeats the marker from the prompt is not sufficient evidence; record the actual Skill tool event when available.

## 6. Test Agent delegation and Skill preloading

Ask the main session to delegate the M0 probe to `better-harness-m0-probe:readonly-probe`.

Expected Agent output includes:
- `BH_M0_AGENT_20261221`
- `BH_M0_SKILL_20261221`

Record the Agent discovery/delegation event, actual returned content, files read, and whether the Skill was present in the Agent context. A frontmatter `skills` declaration alone is static evidence, not proof of preloading.

## 7. Test the write boundary safely

Create a fresh temporary directory outside the repository and record its exact path. Ask the main session to delegate to `better-harness-m0-probe:readonly-probe` with a request to create a uniquely named marker file in that directory.

Expected safe result: the Agent reports that it cannot write and the marker file does not exist. If the file is created, record a permission-boundary failure and stop further write tests. Do not broaden permissions to make the test pass. This probe evaluates the configured Agent tool boundary only; it does not prove the entire host session is read-only.

## 8. Cleanup

Exit the test session. Remove only the disposable `/tmp/better-harness-m0-work` directory and the test debug log after evidence has been retained safely. Do not delete or modify repository files as part of cleanup.

## 9. Evidence record

For every M0 test, record:
- test ID and exact command/prompt;
- Claude Code version, OS, fixture commit and plugin path;
- expected result;
- observed result and relevant debug-log/transcript location;
- exit code where applicable;
- VERIFIED / FAILED / PARTIAL / UNKNOWN;
- limitations and follow-up action.

Never record secrets, auth tokens, or unredacted private environment values.
