# Instrument Counting Data App <!-- omit in toc -->

## Version <!-- omit in toc -->

v0.1.0

## Table of Contents <!-- omit in toc -->

- [Summary](#summary)
- [Limitations](#limitations)
- [Changelog](#changelog)
  - [v0.1.0](#v010)

## Summary

A data app to visualize the number of unique instruments and the number of files uploaded in a given time period.

## Limitations

- The app will query all records in `file_attribute_v1` table when first load. The filtering will happen in memory.
- The filters are not adaptive. For example, the instrument model filter options will not shrink based on the selected instrument type.

## Changelog

### v0.1.0

- Initial version
