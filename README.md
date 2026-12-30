# CNC VOX · ELECNC1836 Fusion postprocessor

CNC VOX uses this Autodesk Fusion postprocessor to generate `.nc` files for its three-axis Blue Elephant ELECNC1836 router running Centroid CNC12.

## Authors and origin

| Contribution | Author |
| --- | --- |
| ELECNC1836 configuration and maintenance | [CNC VOX](https://www.cncvox.com.au/) |
| Centroid milling modifications | swissi (swissi-005) |
| Original Centroid postprocessor | Autodesk, Inc. (revision 42680, 9 March 2020) |

The original source notice remains in the postprocessor. Copyright (C) 2012-2020 by Autodesk, Inc. All rights reserved.

## Using the post

1. Download [Centroid_Mill_CNC_VOX_ELECNC1836.cps](Centroid_Mill_CNC_VOX_ELECNC1836.cps). Keep the filename intact.
2. In Fusion's Manufacture workspace, import the file into a local Post Library for evaluation. Keep the existing cloud post available for comparison.
3. Select the ELECNC1836 setup and confirm the selected post, work offset, tool numbers and retract settings before posting.
4. Review the generated program and simulate the toolpaths before running on the machine. Check the G28 return path against the actual machine and fixtures.

## Program number and filename

**Name/number** is the CNC12 program number. The default numeric check accepts 1 to 99999 and excludes 9100 to 9999. A value such as `1001` is valid.

**File name** is separate. The CNC VOX cloud workflow uses this pattern from the post's `longDescription` field.

```text
{BrisbaneDate}_{FusionFolder}_{documentName}_{nc_program_setup_name}_{nc_program_comment}.nc
```

Automatic naming depends on the separate `CNCVOX1836Names` Fusion add-in and the configured cloud post. This repository contains only the postprocessor and its documentation. The add-in and machine definition are installed separately.

## Default settings

| Setting | Value |
| --- | --- |
| Safe retract and end-of-job Z return | G28 |
| End-of-job XY return | None |
| Rotary axis | None |
| Arc output | Radius mode, 90° maximum sweep in this mode |
| Maximum tool number | 200 |
| Duplicate tool number check | Enabled |
| Sequence numbers and optional stops | Disabled |

## Initial verification

The first import removes extra blank lines and trailing whitespace from the CNC VOX cloud copy. All non-blank lines match after trimming trailing whitespace.

Autodesk CAM Post Processor 5.447.0 produced byte-identical NC output before and after cleanup for the **2D Milling Single Tool**, **2D Milling** and **Drilling Cycles** samples. These samples report `UNNAMED`, so both runs used `--property forceNumeric false`. The post retains its numeric default. These offline comparisons do not verify physical machine operation.
