# Living documentation

## Purpose

`sdlc-lite doc` documents what the system does today, by capability and hard-to-reverse decision, and `sdlc check` validates the format of those files.

## Requirements

### Requirement: Target

`doc`, `doc <id>`, or `doc <area>` SHALL document the whole project, what an item points at, or one part, always from the current code; an unknown ID or an area that cannot be found gets no file and a reason.

#### Scenario: Item target

- WHEN `doc 005` runs
- THEN the behavior that item touched is described as it is now

### Requirement: Stable updates

An existing capability file SHALL change only where the code contradicts it, a behavior is gone, or one is missing; a file whose whole capability is gone is reported, not deleted.

#### Scenario: No change

- WHEN the code did not change
- THEN a new run writes nothing

### Requirement: Recorded decisions only

A decision file SHALL be written only for a decision under a risk trigger whose reason is recorded, and no rationale or option is invented.

#### Scenario: No recorded reason

- WHEN a schema change has no recorded reason
- THEN no decision file is written

### Requirement: Limited writes

Doc MUST write only `docs/specs/`, `docs/decisions/`, and a new `.sdlc/keywords.properties`, and commit nothing.

#### Scenario: Other language

- WHEN the documentation language is not English and no keyword file exists
- THEN one is created with the translated words

### Requirement: Capability validation

`sdlc check docs/specs/<name>.md` SHALL require a title, a non-empty `Purpose`, `Requirements` with uniquely named requirements containing the shall or must word, each with a scenario containing the when and then words, ignoring code blocks and comments, and report line and reason.

#### Scenario: Missing scenario

- WHEN a requirement has no scenario
- THEN check fails with `CAPABILITY_INVALID`

#### Scenario: Broken keyword file

- WHEN the keyword file lacks a key, has a line that is not `key=word`, or is not UTF-8
- THEN check fails with `KEYWORDS_INVALID`; a path that is not a file is refused

### Requirement: Decision validation

`sdlc check docs/decisions/NNNN-<title>.md` SHALL require that file name, a title, and non-empty `Context and Problem Statement`, `Considered Options`, and `Decision Outcome` sections.

#### Scenario: Bad name

- WHEN the file is `use-x.md`
- THEN check fails with `DECISION_INVALID`
