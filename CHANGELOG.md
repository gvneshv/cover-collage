# Changelog

Notable changes to Cover Collage Generator are recorded here. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and project versions follow [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [0.1.1] - 2026-12-04

### Added

- Attach packaged Windows x64 and Linux x64 archives to published GitHub Releases.
- Provide direct README download links to the latest release assets.
- Check desktop preview rendering on Linux in a virtual display.

### Fixed

- Keep app panels and controls inside their rounded panel containers.
- Start the progress bar with the correct API so collage generation can begin.
- Make the activity log visible when it has no messages.

### Changed

- Scale collage previews with CustomTkinter's image widget for high-DPI displays.
- Build release archives from the commit referenced by each published release.

## [0.1.0] - 2026-12-03

### Added

- Provide a desktop interface for downloading Steam covers and generating wallpaper collages.
- Support English and Ukrainian, plus light and dark color themes.
- Save the game list and application settings in the user's application data folder.
- Include command-line tools for downloading covers and generating collages.
- Add automated tests and GitHub Actions workflows for tests and desktop builds.
- Document setup, usage, artwork ownership, and the project's non-commercial attribution license.
- Add packaged Windows x64 and Linux x64 desktop builds to GitHub Actions.

### Fixed

- Keep collage controls available on Linux.
- Recreate the application data folder if it has been removed while the app is open.

### Changed

- Use rounded controls based on the supplied light and dark palettes.
- Highlight wallpaper generation with each theme's accent color.
- Limit automated desktop builds to Windows x64 and Linux x64.
- Build test archives from pushes to `main` as well as version tags.

## Release notes

The `[Unreleased]` section tracks changes after the latest version. When publishing a version, move its completed notes into a dated version section, then start a fresh `[Unreleased]` section. Use only that version's notes as the GitHub Release description.
