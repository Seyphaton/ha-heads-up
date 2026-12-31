# Release

Releases `v0.1.0` to `v0.4.0` follow the steps below (D-020: tags and pushes only with the maintainer's explicit approval). The pre-releases `v1.0.0-alpha.1` to `v1.0.0-alpha.8` were tagged and pushed on the hub branch (D-196); `v1.0.0-alpha.9`, `v1.0.0-alpha.10` and `v1.0.0-beta.1` were tagged and pushed; 1.0.0 is released from `main`. 1.1.0 is built on `release/1.1`; `v1.1.0-beta.1` (D-226), `v1.1.0-beta.2` (D-228) and `v1.1.0-beta.3` (D-233) are tagged and pushed there; "Releasing 1.1.0" is the open runbook. 2.1.0 is built on `release/2.1`; `v2.1.0-beta.2` and `v2.1.0-beta.3` are tagged and pushed (D-261, D-267) and `release/2.1` is merged into `main` (2026-11-23), so `main` carries 2.1.0-beta.3; "Releasing 2.1.0" is the open runbook. 2.0.0 is built on `release/2.0`, which holds `release/1.1`; `v2.0.0-beta.1` is tagged and pushed there (D-243); `v2.0.0-beta.2` (D-247), `v2.0.0-beta.3` (D-248, broken: no introduction) and `v2.0.0-beta.4` (D-249) and `v2.0.0-beta.5` (D-252) are tagged and pushed; `release/2.0` is merged into `main` (D-252), so `main` carries 2.0.0-beta.5; the GitHub pre-release is the maintainer's step.

## Before the first release (maintainer, on github.com)
1. CI: open the Actions tab of `Seyphaton/ha-heads-up`. Workflows `CI` (jobs `python`, `python-ha-2026-9`, `card`) and `Validate` (jobs `hacs`, `hassfest`) must be green on `main`. They had never run before the first push.
2. Settings > General > Danger Zone > Change visibility > Public. HACS only works with public repositories (N-18).
3. About (gear icon on the repository page): set the description and topics.
   - Description: `Notification hub for Home Assistant: banners, push, popups, speech and mail with policies for who gets what and when` (the 0.x text, "Dismissible dashboard banners ...", is outdated)
   - Topics: `home-assistant`, `hacs`, `home-assistant-custom-component`, `lovelace`, `notifications`, `banner`
4. Settings > General > Features: Issues enabled (the HACS Action checks it; the bug report template needs it).
5. Settings > Code security: enable private vulnerability reporting (`SECURITY.md` asks reporters to use it).
6. Try the integration once on your own Home Assistant (copy `custom_components/heads_up`, restart, add the integration, add the card). It has only been run on the dev instance.

## Publish 0.1.0
1. `make check`, `make hassfest` and `make dev-smoke` green; the release commit is pushed and CI is green on it.
2. Tag and push the tag:

   ```bash
   git tag -a v0.1.0 -m "Heads Up 0.1.0"
   git push origin v0.1.0
   ```

3. github.com > Releases > Draft a new release > choose tag `v0.1.0` > title `0.1.0` > paste the `[0.1.0]` section of `CHANGELOG.md` as the notes > Publish. HACS reads versions from releases, not tags (N-18).
4. Add the repository to HACS as a custom repository (README, "With HACS") and download it to check the install path.

## Releasing 1.0.0 (the hub)
State: `main` is at 0.4.0 and has no commit that `hub/h9e-wizard` lacks, so the merge is a fast-forward. The branch holds the hub, the panel and every change since 0.4.0. Its manifest says `1.0.0-beta.1`; the tags `v1.0.0-alpha.2` to `v1.0.0-alpha.8` are pushed on the branch (D-133, D-154, D-196). Nothing is merged to `main`, and there is no 1.0.0 (D-020: the maintainer decides).
1. Real-device checks first (`docs/OPEN_QUESTIONS.md`, hub section): a Companion push with buttons, the iOS critical level and the Android alarm, snooze and acknowledge from a phone, speech on a speaker and a satellite, mail through a real server, the popup on a wall tablet. While they are open, release another pre-release instead (step "Later releases", version `1.0.0-alpha.N`).
2. Decide the version (1.0.0). Rename `[Unreleased]` in `CHANGELOG.md` to it, with the date, and fold the alpha blocks into the notes of 1.0.0 or keep them below it. Set `version` in `custom_components/heads_up/manifest.json` and commit that on the branch.
3. `make check`, `make hassfest` and `make dev-smoke` green on a clean instance (`make dev-reset`, `make dev-up`, `make dev-onboard`); push the branch and read the CI result (jobs `python` on 2026.10.4, `python-ha-2026-9` on 2026.9.4, `card`; workflow `Validate`).
4. Merge `hub/h9e-wizard` into `main` (fast-forward) and push `main`, only on the maintainer's explicit approval.
5. Tag `v1.0.0` on the merge commit, push the tag, create the GitHub release (not a pre-release) with the 1.0.0 section as notes.
6. Update the README status and the HACS notes if they changed. The README's absolute image and document URLs already point at `main` (done 2026-11-12; they show nothing on GitHub until `main` has the merge, D-176).

## Releasing 1.1.0
State: `release/1.1` was cut from `main` at `c5af204` (D-207); 1.0.x fixes go to `main` and are merged into `release/1.1`. Manifest `1.1.0-beta.3` (D-233). Nothing is merged to `main`.
1. Real-device checks (`docs/OPEN_QUESTIONS.md`, section 1.1.0): speech volume and restore on a plain player and on Sonos, quiet hours and Presence on a real phone, home from an entity, the Severities colors on a phone. While they are open, release another pre-release (`1.1.0-beta.N`: manifest version, commit, tag, push).
2. Merge `main` into `release/1.1` if `main` moved. Rename `[Unreleased]` in `CHANGELOG.md` to `[1.1.0]` with the date and set `version` in the manifest to `1.1.0`.
3. `make check`, `make hassfest` and `make dev-smoke` green; an upgrade from a 1.0.0 setup on the dev instance converts Away policies; push the branch and read CI.
4. Merge `release/1.1` into `main` and push `main`, only on the maintainer's explicit approval.
5. Tag `v1.1.0` on `main`, push the tag, create the GitHub release (not a pre-release) with the 1.1.0 section as notes.

## Releasing 2.0.0
State: `release/2.0` was cut from `main` at `c5af204` and holds `release/1.1` (merged 2026-11-20, D-231), so 1.1.0 is not released on its own. Manifest `2.0.0` (D-254, released; the steps below are kept as the record); `release/2.0` and the tags `v2.0.0-beta.1` to `v2.0.0-beta.6` are pushed; `main` was fast-forwarded (D-252, at beta.5) to `release/2.0` (D-252). Step 4 below (merge into `main`) is therefore done for the beta; 2.0.0 itself still needs step 2 (CHANGELOG date and manifest `2.0.0`) and the tag `v2.0.0`. The first start converts policies to entry version 3.1; 1.x cannot read that (N-109), so the CHANGELOG and `docs/setup.md#upgrading` tell users to back up first.
1. Real-device checks (`docs/OPEN_QUESTIONS.md`, sections 2.0.0 design, 1.1.0 and hub). While they are open, release pre-releases (`2.0.0-beta.N`: manifest version, commit, tag, push on the maintainer's approval).
   - `v2.0.0-beta.1`, on the maintainer's approval: push `release/2.0` (`git push -u origin release/2.0`), read CI, tag the prepared commit (`git tag -a v2.0.0-beta.1 -m "2.0.0-beta.1"`), push the tag, create the GitHub pre-release with the `[Unreleased]` section of `CHANGELOG.md` as notes, its "Before you upgrade" list first. Mark it a pre-release, so HACS offers it only to users who show beta versions.
   - `v2.0.0-beta.2` to `v2.0.0-beta.6`, on the maintainer's approval: push `release/2.0` if it is ahead, read CI, tag the prepared commit (`git tag -a v2.0.0-beta.N -m "2.0.0-beta.N"`), push the tag, create the GitHub pre-release (mark it a pre-release) with the `[Unreleased]` section of `CHANGELOG.md` as notes, its "Before you upgrade" list first.
2. Merge `main` into `release/2.0` if `main` moved. Rename `[Unreleased]` in `CHANGELOG.md` to `[2.0.0]` with the date and set `version` in the manifest to `2.0.0`.
3. `make check`, `make hassfest` and `make dev-smoke` green on a clean instance; an upgrade from a 1.1 setup on the dev instance converts the policies and shows the check list; push the branch and read CI.
4. Merge `release/2.0` into `main` and push `main`, only on the maintainer's explicit approval. `release/1.1` needs no own merge.
5. Tag `v2.0.0` on `main`, push the tag, create the GitHub release (not a pre-release) with the 2.0.0 section as notes. The tags `v1.1.0-beta.*` stay as they are.

## Releasing 2.1.0
State: `release/2.1` was cut from `main` at 2.0.0 and is merged into `main` (2026-11-23, `32a06d7`), so `main` and `release/2.1` have the same tree and manifest `2.1.0-beta.3` (D-267). `v2.1.0-beta.2` and `v2.1.0-beta.3` are tagged and pushed; the GitHub pre-release is the maintainer's step. There are no breaking changes (D-262): the CHANGELOG has no "Before you upgrade" for 2.1.0.
1. Real-device checks (`docs/OPEN_QUESTIONS.md`): Android 16 Live Update, iOS 17.2 Live Activity, the iOS communication-notification look; the new panel pages at phone width and in dark mode. While they are open, release `2.1.0-beta.N` (manifest version, commit, tag, push, on the maintainer's approval).
2. Rename `[Unreleased]` in `CHANGELOG.md` to `[2.1.0]` with the date and set `version` in the manifest to `2.1.0`.
3. `make check`, `make hassfest` and `make dev-smoke` green; push `release/2.1` and read CI.
4. Merge `release/2.1` into `main` and push `main`, only on the maintainer's explicit approval.
5. Tag `v2.1.0` on `main`, push the tag, create the GitHub release (not a pre-release) with the 2.1.0 section as notes.

## Releasing 3.0.0
State: `release/3.0` was cut from `main` at 2.1.0-beta.3 and has `main` merged in. Manifest `3.0.0` (D-290), CHANGELOG `[3.0.0]` dated 2026-11-25; the branch is merged into `main`; the tags `v3.0.0-beta.1`, `v3.0.0-beta.2` and `v3.0.0` are pushed after the checks of step 3. It holds Phase 22 (personal inbox) and Phase 23 (messages between people, approved 2026-11-24).
1. Real-device checks (`docs/OPEN_QUESTIONS.md`, inbox section): a push on iOS and Android with the inbox on, the inbox card on a real dashboard (sections and masonry), All notifications with a real speaker. While they are open, release `3.0.0-beta.N` (manifest version, commit, tag, push, on the maintainer's approval).
2. `v3.0.0-beta.2` (and `v3.0.0-beta.1` before it), on the maintainer's order: read CI on the pushed branch, `git tag -a v3.0.0-beta.2 -m "3.0.0-beta.2"`, push the tag, create the GitHub pre-release with the `[Unreleased]` section as notes.
3. Rename `[Unreleased]` to `[3.0.0]` with the date, set `version` to `3.0.0`, `make check`, `make hassfest` and `make dev-smoke` green, push, read CI.
4. Merge `release/3.0` into `main` and push `main`, only on the maintainer's order. Tag `v3.0.0` on `main`, push the tag, create the GitHub release (not a pre-release).

## Releasing 3.1.0
State: `feature/custom-channels` was cut from `main` at `a5cbcce` (D-301), holds the delivery fixes D-310 to D-313 and is merged into `main` (`0cea203`, pull request 2). Manifest `3.1.0-beta.1` (D-314), CHANGELOG `[Unreleased]`. Tag `v3.1.0-beta.1` pushed on 2026-11-30 and its GitHub pre-release published by the maintainer. `3.1.0-beta.2` (D-318, manifest) adds the panel fix D-315 and shared screens (D-316, D-317) from `feature/shared-screens`, as a pull request into `main` (merged, tag `v3.1.0-beta.2` pushed 2026-11-30, pre-release published 2026-12-01). `3.1.0-beta.3` (D-320) adds D-319, Presence holding a channel with one destination, on `feature/presence-fixed-channels`; it was merged (pull request 5) and tagged `v3.1.0-beta.3` on 2026-12-09. `3.1.0` (D-321, manifest `3.1.0`, CHANGELOG `[3.1.0] - 2026-12-13`) followed on the same branch: merged as pull request 7 (`7b9e9b0`), tag `v3.1.0` pushed 2026-12-13. The first start raises the stores of banners, deliveries and trace to version 3 (D-302); an earlier release does not load them.
1. Real checks (`docs/OPEN_QUESTIONS.md`, custom channels): a real notify entity and a real notify action, a value per person with a real service, the new panel screens in German, French and Spanish and on a narrow screen; and the open iOS push checks of 3.0.2. While they are open, release `3.1.0-beta.N`.
2. `v3.1.0-beta.1`, on the maintainer's order: push the branch (`git push -u origin feature/custom-channels`; done 2026-11-30, `Validate` green) and read CI. A branch push runs `Validate` only; the `CI` jobs (`python`, `python-ha-2026-9`, `card`) need a pull request or a push to `main`. Merge into `main` if the maintainer wants the pre-release from `main`. Tag the commit whose manifest says `3.1.0-beta.1` (`git tag -a v3.1.0-beta.1 -m "3.1.0-beta.1"`), push the tag, create the GitHub pre-release (marked as pre-release) with the `[Unreleased]` section as notes, "Before you upgrade" first. Check the asset `heads_up.zip` on it (below).
3. `v3.1.0-beta.2`: on the pull request from `feature/shared-screens`, read CI (`python`, `python-ha-2026-9`, `card`, `Validate`). Merge into `main`, then tag the merge commit `v3.1.0-beta.2`, push the tag and create the GitHub pre-release as in step 2, each only on the maintainer's order. Open real checks: a real wall display and location source (`docs/OPEN_QUESTIONS.md`, Phase 25).
4. `v3.1.0-beta.3` (done 2026-12-09), on the maintainer's order: push `feature/presence-fixed-channels`, open a pull request into `main`, read CI (`python`, `python-ha-2026-9`, `card`, `Validate`; `card` is the first run of the new vitest cases). Open real check: an announcement held and sent on a real speaker.
5. For 3.1.0 (D-321): rename `[Unreleased]` to `[3.1.0]` with the date and set `version` to `3.1.0` (done 2026-12-13); `make test`, `make lint`, `make typecheck`, `make docs-check` and `make hassfest` green (`make test-card` runs in CI); push, pull request, read CI (green on `7b9e9b0`).
6. Merge into `main` (done), tag `v3.1.0` on the merge commit and push the tag (done 2026-12-13). Open: the GitHub release (not a pre-release, `[3.1.0]` as notes, maintainer's step) and the check of `heads_up.zip`.

## Releasing 3.2.0
State: `feature/multi-entity-rules` holds Phase 26 (D-323), Phase 13 (D-324) and step 14a (D-326) on top of `main` at 3.1.0. Manifest `3.2.0-beta.3` (D-332), CHANGELOG `[Unreleased]`. `v3.2.0-beta.1` (D-327) and `v3.2.0-beta.2` (D-330, summary banner D-329) are merged, tagged and published; `3.2.0-beta.3` adds the panel save message from `fix/save-error-reason`, the acknowledgement and popup fixes (D-331) and the Marketplace listing (D-328). It is prepared on `release/3.2.0-beta.3`; open the pull request from that branch, because `fix/save-error-reason` alone lacks D-331. Merged as pull request 8 (fast-forward, 2026-12-22); tag `v3.2.0-beta.1` pushed on `4a8ea22`. The GitHub pre-release is the maintainer's step.
1. Open real checks (`docs/OPEN_QUESTIONS.md`): many pushes from one rule on a real phone, the label and area pickers, the new texts in German, French and Spanish.
2. `v3.2.0-beta.1` and `v3.2.0-beta.2` (done) and `v3.2.0-beta.3`, each step only on the maintainer's order: open a pull request into `main`, read CI (`python`, `python-ha-2026-9`, `card`, `Validate`), merge, tag the merge commit (`git tag -a v3.2.0-beta.N -m "3.2.0-beta.N"`), push the tag, create the GitHub pre-release (marked as pre-release) with the `[Unreleased]` section as notes, "Before you upgrade" first. Check the asset `heads_up.zip`.
3. `v3.2.0-beta.4` (D-336), prepared on `fix/summary-details` from `main` (summary text D-334 and popup D-335; `main` is merged in, so it also holds the speech fixes D-333). On the maintainer's order: pull request into `main`, read CI, merge, tag `v3.2.0-beta.4`, push the tag, create the GitHub pre-release as above. Open real check: a tap on a summary push on a phone, and the popup in Home Assistant.
4. For 3.2.0 (prepared on `release/3.2.0`, D-337): the CHANGELOG heading and the manifest are set. On the maintainer's order: push, pull request into `main`, read CI, merge, tag `v3.2.0` on the merge commit, push the tag, create the GitHub release (not a pre-release), check `heads_up.zip`. Still not checked: the real checks in steps 1 and 3.

## Release asset (from 3.0.1, D-291)
`hacs.json` sets `zip_release` with `filename` `heads_up.zip`, so every release needs that asset; without it an install of that version fails. The workflow `.github/workflows/release.yml` builds it with `scripts/build_release_zip.sh` (also `make release-zip`, output `dist/heads_up.zip`) and uploads it when a release is published; it fails if `manifest.json` does not match the tag.
- After publishing a release: open its Actions run `Release asset` and check that `heads_up.zip` is listed among the release assets.
- A release that has no asset (or an old one): Actions > Release asset > Run workflow > enter the tag.
- `v3.0.0` has no asset and stays as it is; the counter starts with `v3.0.1`.

## Default HACS list (optional)
Custom-repository installs work without this. For the default list (N-54): the repository is public, the HACS Action and hassfest pass without ignores, a full GitHub release exists. Then fork `hacs/default`, create a branch from `master`, add `Seyphaton/ha-heads-up` to the file `integration` in alphabetical order, and open a pull request from a personal account with the template filled in.

## Later releases
1. Update `version` in `custom_components/heads_up/manifest.json` (SemVer) and `CHANGELOG.md` (Keep a Changelog, from real commits), and commit and push that before tagging. The tag must point at a commit whose manifest has the same version (0.2.0 was tagged without it, so 0.2.1 exists).
2. `make check`, `make hassfest` and `make dev-smoke` green; CI green.
3. Commit, tag `vX.Y.Z`, push the tag, create the GitHub release.
4. The card URL carries `?v=<manifest version>-<file hash>`, so browsers fetch the new card after the HA restart, even if the version was not bumped (D-050).

Compatibility policy: DESIGN.md §13.
