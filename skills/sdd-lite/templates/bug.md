# BUG — <short name>

**ID:** NNN-name · **Status:** open · **Date:** YYYY-MM-DD

**Branch:** `fix/NNN-name` <record the effective local branch>.

<Store this bug record at `.sdd-lite/bugs/NNN-name/bug.md`; its short flow continues through Code and Review without a Spec or Plan.>

## Problem

<observed behavior vs expected behavior; who is affected; severity>

## Reproduction

<minimal steps, input, environment; or "not reproducible" with what was checked>

## Root cause

<verified cause with file/line evidence; mark any part still an assumption>

## Fix

<the smallest change that fixes the cause; files touched; what must NOT change (contracts, data)>

Credentials, permissions, and access the fix needs belong in this Fix section: name each and where it is approved or supplied (never secret values), or write `None`.

## Open decisions

<`None`, or each unresolved question or decision that blocks the fix. `bug.md` cannot be approved while this is not `None`.>

## Tasks

- **BNNN-01 — <outcome>.** **Acceptance:** given <state>, when <action>, then <observable result>. **Test:** <regression test expected to fail before the fix>. **Gate:** <focused checks from project-context>.

<Usually one task; add more only when they are independently verifiable. Code records status and evidence in execution.md.>

## Notes

<deviations or decisions during the fix; omit if none>
