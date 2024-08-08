# Developing instrument-counting <!-- omit in toc -->

## Table of contents <!-- omit in toc -->

- [Getting started](#getting-started)
- [Editing markdown files](#editing-markdown-files)
- [Directory structure](#directory-structure)
- [Running tests](#running-tests)
- [Publishing](#publishing)

## Getting started

- Add pre-commit as a commit hook with `pre-commit install`
- Install the project with `poetry install`
- Start the app with `poe start` 🚀 (or `poetry run poe start` if you do not have [poethepoet](https://poethepoet.natn.io/index.html) installed)
- See other tasks configured for the project with `poe -h`

## Editing markdown files

The tables of contents are generated and automatically updated by the VSCode extension “Markdown All in One”.
If using vscode, please install the extension.

## Directory structure

The directory structure follows that of standard Python repositories using `poetry`.

Python code meant to be imported or otherwise used by this data app should only be added to the `ts_data_app_instrument_counting` directory. Tests should all be located in the `__tests__` directory.

## Running tests

Unit tests and integration tests are located in the `__tests__/unit` and `__tests__/integration` directories, respectively.

To run all tests, execute `poetry run pytest` or `poe test`.

## Publishing

> [!WARNING]
> Once a data app has been published to an environment, it is VERY hard to remove it.

PR builds are automatically created and published to dev/uat TDP environments when creating or updating a pull request.
Regardless of the ts-data-app-instrument-counting version, PRs are published with the version `0.0.{PR number}`.

Releases of the app can be made from `main` (or release) branches. Use the Github GUI to create a new release from `main` and name the new tag according to the app version using the form `vX.Y.Z`. This triggers the _Publish Tag_ github action that automatically publishes to dev/uat environments. The same action also publishes to prod after approval, depending on the squad, usually from the squad admin team.
