# Instrument Tracking Data App <!-- omit in toc -->

## Version <!-- omit in toc -->

v0.3.0

## Table of Contents <!-- omit in toc -->

- [Summary](#summary)
- [Limitations](#limitations)
- [Changelog](#changelog)
  - [v0.3.0](#v020)
  - [v0.2.0](#v021)
  - [v0.2.0](#v020)
  - [v0.1.0](#v010)

## Summary

A data app to visualize the number of unique instruments and the number of files uploaded in a given time period.

Please see the [getting started guide](https://tetrascience.zendesk.com/hc/en-us/articles/37592806640781-Tetra-Instrument-Tracking-App-Setup-Guide) on the TetraConnect Hub.

## Local Development

For local development without AWS credentials, the app supports a **Development Mode** that uses mock data:

1. Copy `.env.example` to `.env`
2. Ensure `DEVELOPMENT_MODE=true` is set
3. Run `poetry install` and `poetry run poe start`

See [CONTRIBUTING.md](CONTRIBUTING.md) for detailed setup instructions.

## Limitations

- The app is not optimized for performance. The performance will depend on the number of data being queried.

## Changelog

### v0.3.0

- The app does not load an initial file count plot, but waits for the user to select and apply a filter condition (e.g. date range) before showing any data.

#### Known issue in v0.3.0

There is a known issue in v0.3.0 that can cause the Instrument Tracking UI to fail to render and show a blank
screen. This error occurs when changing the date range filter before taking any other actions in the UI. To
resolve this issue you can refresh the page and the filter will then work. This issue only occurs once when
application first starts, so we recommend taking the following steps when installing v0.3.0 of the Instrument
Tracking app:

1. Install the app
2. Load the app UI
3. Refresh the page
4. Change the date range filter

If this is done after installing the app, no other users will experience this issue.

### v0.2.1

- Adds support for instrument_identifier as a label for instrument identification, similar to the existing instrument_serial_number and instrument_name options

### v0.2.0

- Update to use the TetraScience recommended labels as filter options and unique label options
- Only load data within the selected date range
- Make the filters adaptive
- Plot graph by month by default
- Set default time range for the date picker
- Display all files with the current filters applied
- Various UI improvements for better user experience

### v0.1.0

- Initial version
