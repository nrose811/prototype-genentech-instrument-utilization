# Developing instrument-tracking <!-- omit in toc -->

## Table of contents <!-- omit in toc -->

- [Getting started](#getting-started)
  - [Set up your AWS credentials locally](#set-up-your-aws-credentials-locally)
  - [Start Streamlit](#start-streamlit)
- [Formatting files](#formatting-files)
- [Editing markdown files](#editing-markdown-files)
- [Directory structure](#directory-structure)
  - [Testing](#testing)
- [Publishing](#publishing)

## Getting started

### Option 1: Development Mode (Recommended for Local Development)

Development mode uses mock data instead of connecting to AWS Athena, making it easy to develop and test locally without AWS credentials.

1. Install the project with `poetry install`
2. Create a `.env` file from the example:
   ```bash
   cp .env.example .env
   ```
3. Make sure `DEVELOPMENT_MODE=true` is set in your `.env` file (this is the default)
4. Start the app with `poe start` 🚀 (or `poetry run poe start` if you do not have [poethepoet](https://poethepoet.natn.io/index.html) installed)
   - See other tasks configured for the project with `poe -h`

The app will now use mock instrument tracking data. You'll see a warning banner at the top indicating development mode is active.

### Option 2: Production Mode (AWS Athena)

To test with real data from AWS Athena:

1. Set up your AWS credentials locally:
   - Copy and paste your `ts-developers` account access key in to `~/.aws/credentials` file and use it as the default profile
   - Make sure your sso login is active by running `aws sso login` and choose `ts-developers` account because the test org is on DEV. See input_data.py for the env and org info.

2. Set `DEVELOPMENT_MODE=false` in your `.env` file (or remove the variable entirely)

3. Start the app with `poe start` 🚀

## Formatting files

1. (can skip if pre-commit is already installed) Add pre-commit as a commit hook with `pre-commit install`
2. Run `pre-commit run --all-files`

## Editing markdown files

The tables of contents are generated and automatically updated by the VSCode extension “Markdown All in One”.
If using vscode, please install the extension.

## Directory structure

The directory structure follows that of standard Python repositories using `poetry`.

Python code meant to be imported or otherwise used by this data app should only be added to the `ts_data_app_instrument_tracking` directory. Tests should all be located in the `__tests__` directory.

### Testing

The project includes unit tests that can be run with pytest. Some tests require AWS credentials to access Athena, while others use mocked data.

To run all tests:

```bash
poetry run pytest
# or using poe
poetry run poe test
```

To run tests without AWS credentials (useful for CI/CD):

```bash
poetry run pytest -m "not requires_aws"
# or using poe
poetry run poe test-no-aws
```

To run only tests that require AWS credentials:

```bash
pytest -m "requires_aws"
```

## Publishing

> [!WARNING]
> Once a data app has been published to an environment, it is VERY hard to remove it.

PR builds are automatically created and published to dev/uat TDP environments when creating or updating a pull request.
Regardless of the ts-data-app-instrument-tracking version, PRs are published with the version `0.0.{PR number}`.

Releases of the app can be made from `main` (or release) branches. Use the Github GUI to create a new release from `main` and name the new tag according to the app version using the form `vX.Y.Z`. This triggers the _Publish Tag_ github action that automatically publishes to dev/uat environments. The same action also publishes to prod after approval, depending on the squad, usually from the squad admin team.
