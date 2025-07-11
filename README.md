# Instrument Tracking Data App <!-- omit in toc -->

## Version <!-- omit in toc -->

v0.2.0

## Table of Contents <!-- omit in toc -->

- [Summary](#summary)
- [Limitations](#limitations)
- [Changelog](#changelog)
  - [v0.2.0](#v020)
  - [v0.1.0](#v010)

## Summary

A data app to visualize the number of unique instruments and the number of files uploaded in a given time period.

Please see the [getting started guide](https://tetrascience.zendesk.com/hc/en-us/articles/37592806640781-Tetra-Instrument-Tracking-App-Setup-Guide) on the TetraConnect Hub.

## Limitations

- The app will query all records in `file_attribute_v1` table when first load. The filtering will happen in memory.
- The filters are not adaptive. For example, the instrument model filter options will not shrink based on the selected instrument type.

## Changelog

### v0.2.0

- Update to use the TetraScience recommended labels as filter options and unique label options
- Plot graph by month by default
- Set default time range for the date picker
- Various UI improvements for better user experience

### v0.1.0

- Initial version
