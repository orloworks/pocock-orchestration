# 17: Setup checks for a commit identity on every machine that runs a writer

Status: needs-triage
Category: bug
Blocked by: None
Stage: 3. Found by the ticket 08 pilot.

## Parent

[`08-geekom-pilot.md`](08-geekom-pilot.md)

## What happened

The Geekom builder in the ticket 08 pilot found that git had no commit identity on that machine, so it supplied one for that single commit. Each worker picking its own identity means commits on the same run can carry different authors, and an unattended worker might stop instead.

## What to build

Setup's machine checks report a missing `user.name` or `user.email` for each environment a writer route names, and the owner sets them. Leave the values to the owner; the check reports only whether each one is set.
